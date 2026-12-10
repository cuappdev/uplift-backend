import functools
import logging
from datetime import timedelta, timezone
from flask_jwt_extended import JWTManager
from src.utils.constants import SERVICE_ACCOUNT_PATH, JWT_SECRET_KEY
from datetime import datetime
from flask import Flask, jsonify, render_template
from sqlalchemy import text
from graphene import Schema
from graphql.utils import schema_printer
from src.database import db_session, init_db
from src.database import Base as db
from src.database import db_url, db_user, db_password, db_name, db_host, db_port
from flask_migrate import Migrate
from src.schema import Query, Mutation, UserPrivacyMiddleware
from flasgger import Swagger
from flask_graphql import GraphQLView
from src.models.token_blacklist import TokenBlocklist
import firebase_admin
from firebase_admin import credentials


def initialize_firebase():
    if not firebase_admin._apps:
        if SERVICE_ACCOUNT_PATH:
            cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
            firebase_app = firebase_admin.initialize_app(cred)
        else:
            raise ValueError("GOOGLE_SERVICE_ACCOUNT_PATH environment variable not set.")
    else:
        firebase_app = firebase_admin.get_app()
    logging.info("Firebase app created...")
    return firebase_app


# Set up logging at module level
logging.basicConfig(format="%(asctime)s %(levelname)-8s %(message)s", level=logging.INFO, datefmt="%Y-%m-%d %H:%M:%S")
logger = logging.getLogger(__name__)


def create_app(run_migrations=False):
    """
    Application factory for Flask app.

    Args:
        run_migrations: If True, configure app for migrations only (no scrapers)

    Returns:
        Configured Flask application
    """
    logger.info("Initializing application")
    initialize_firebase()

    # Create and configure Flask app
    app = Flask(__name__)
    app.debug = True
    logger.info("Flask app created with debug=%s", app.debug)

    # Verify all required database variables are present
    if not all([db_user, db_password, db_name, db_host, db_port]):
        logger.error("Missing required database configuration variables")
        raise ValueError(
            "Missing required database configuration. " "Please ensure all database environment variables are set."
        )

    # Configure database
    logger.info("Configuring database connection to %s:%s/%s", db_host, db_port, db_name)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Set up extensions
    logger.info("Setting up Flask extensions")
    migrate = Migrate(app, db)
    schema = Schema(query=Query, mutation=Mutation)
    swagger = Swagger(app)

    app.config["JWT_SECRET_KEY"] = JWT_SECRET_KEY
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=30)

    jwt = JWTManager(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload: dict) -> bool:
        jti = jwt_payload["jti"]
        return db_session.query(TokenBlocklist.id).filter_by(jti=jti).scalar() is not None

    # Configure routes
    logger.info("Configuring routes")

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/health")
    def health_check():
        try:
            db_session.execute(text("SELECT 1"))
            return jsonify({"status": "healthy", "database": "connected"}), 200
        except Exception:
            return jsonify({"status": "unhealthy", "database": "disconnected"}), 503

    app.add_url_rule(
        "/graphql",
        view_func=GraphQLView.as_view("graphql", schema=schema, graphiql=True, middleware=[UserPrivacyMiddleware()]),
    )

    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db_session.remove()

    # Initialize database
    logger.info("Initializing database")
    init_db()

    # Create schema.graphql
    logger.info("Generating GraphQL schema file")
    with open("schema.graphql", "w+") as schema_file:
        schema_file.write(schema_printer.print_schema(schema))
        schema_file.close()

    # Configure and run scrapers if not in migration mode
    if not run_migrations:
        logger.info("Setting up scrapers and scheduled tasks")
        setup_scrapers(app)
    else:
        logger.info("Running in migration mode - scrapers disabled")

    logger.info("Application initialization complete")
    return app


def setup_scrapers(app):
    """Set up scrapers and scheduled tasks"""
    # Import scraper-related modules only when needed
    from flask_apscheduler import APScheduler
    from src.scrapers.capacities_scraper import fetch_capacities, update_hourly_capacity
    from src.scrapers.reg_hours_scraper import (
        fetch_reg_building,
        fetch_reg_facility,
        load_reg_building,
        load_reg_facility,
    )
    from src.scrapers.scraper_helpers import clean_past_hours
    from src.scrapers.sp_hours_scraper import fetch_sp_facility, load_special_hours
    from src.scrapers.equipment_scraper import scrape_equipment
    from src.scrapers.class_scraper import fetch_classes
    from src.scrapers.activities_scraper import fetch_activity
    from src.utils.utils import create_gym_table
    from src.models.openhours import OpenHours
    import os

    logger = logging.getLogger(__name__)
    logger.info("Beginning scraper configuration")

    # Initialize scheduler
    scheduler = APScheduler()
    logger.info("APScheduler initialized")

    def release_db_session(job):
        """
        Remove the job thread's DB session after every run.

        Jobs run on pooled threads that each keep their own scoped session. Without this,
        a failed transaction (e.g. a dropped DB connection) leaves that thread's session
        unusable, and every later job scheduled onto it fails with PendingRollbackError.
        """

        @functools.wraps(job)
        def wrapper(*args, **kwargs):
            try:
                return job(*args, **kwargs)
            finally:
                db_session.remove()

        return wrapper

    def refresh_hours():
        """
        Replace all stored hours with freshly scraped ones.

        Everything is loaded before the old hours are deleted, so if the sheet
        can't be read the error is raised and the old hours are kept.
        """
        reg_facility = load_reg_facility()
        reg_building = load_reg_building()
        special = load_special_hours()

        db_session.query(OpenHours).delete()
        fetch_reg_facility(reg_facility)
        fetch_reg_building(reg_building)
        fetch_sp_facility(special)
        clean_past_hours()

    # Scrape hours every 15 minutes
    @scheduler.task("interval", id="scrape_hours", seconds=900)
    @release_db_session
    def scrape_hours():
        job = scheduler.get_job("scrape_hours")
        next_run = job.next_run_time.strftime("%Y-%m-%d %H:%M:%S") if job and job.next_run_time else "Unknown"
        logging.info('Running job "scrape_hours (trigger: interval[0:15:00], next run at: %s EST)"', next_run)
        try:
            logging.info("Scraping hours from the website and sheets...")
            refresh_hours()
            logging.info(
                'Job "scrape_hours (trigger: interval[0:15:00], next run at: %s EST)" executed successfully', next_run
            )
        except Exception as e:
            logging.error(f"Error in scrape_hours: {e}")

    # Scrape capacities every 10 minutes
    @scheduler.task("interval", id="scrape_capacities", seconds=600)
    @release_db_session
    def scrape_capacities():
        job = scheduler.get_job("scrape_capacities")
        next_run = job.next_run_time.strftime("%Y-%m-%d %H:%M:%S") if job and job.next_run_time else "Unknown"
        logging.info('Running job "scrape_capacities (trigger: interval[0:10:00], next run at: %s EST)"', next_run)
        try:
            logging.info("Scraping capacities from C2C...")
            fetch_capacities()
            logging.info(
                'Job "scrape_capacities (trigger: interval[0:10:00], next run at: %s EST)" executed successfully',
                next_run,
            )
        except Exception as e:
            logging.error(f"Error in scrape_capacities: {e}")

    # Scrape classes every hour
    @scheduler.task("interval", id="scrape_classes", seconds=3600)
    @release_db_session
    def scrape_classes():
        job = scheduler.get_job("scrape_classes")
        next_run = job.next_run_time.strftime("%Y-%m-%d %H:%M:%S") if job and job.next_run_time else "Unknown"
        logging.info('Running job "scrape_classes (trigger: interval[1:00:00], next run at: %s EST)"', next_run)
        try:
            logging.info("Scraping classes from group-fitness-classes...")
            fetch_classes(10)
            logging.info(
                'Job "scrape_classes (trigger: interval[1:00:00], next run at: %s EST)" executed successfully', next_run
            )
        except Exception as e:
            logging.error(f"Error in scrape_classes: {e}")

    @scheduler.task("interval", id="cleanup_expired_tokens", hours=24)
    @release_db_session
    def cleanup_expired_tokens():
        logger.info("Deleting expired tokens...")
        now = datetime.now(timezone.utc)
        db_session.query(TokenBlocklist).filter(TokenBlocklist.expires_at < now).delete()
        db_session.commit()

    # Update hourly average capacity every hour
    @scheduler.task("cron", id="update_capacity", hour="*")
    @release_db_session
    def scheduled_job():
        current_time = datetime.now()
        current_day = current_time.strftime("%A").upper()
        current_hour = current_time.hour
        try:
            logging.info(f"Updating hourly average capacity for {current_day}, hour {current_hour}...")
            update_hourly_capacity(current_day, current_hour)
        except Exception as e:
            logging.error(f"Error updating hourly average capacity for {current_day}, hour {current_hour}: {e}")

    # We're now handling job execution logging within each task function

    # Initialize scheduler
    logger.info("Starting scheduler")
    scheduler.init_app(app)
    # Register weekly rollover before starting the shared scheduler.
    from src.utils.workout_streaks import schedule_weekly_rollover

    schedule_weekly_rollover(scheduler, db_session)

    scheduler.start()

    # Run initial scraping
    logger.info("Running initial scraping...")
    try:
        create_gym_table()
        logger.info("Gym table created")
    except Exception as e:
        logger.error(f"Error creating gym table: {e}")
        db_session.rollback()

    # Run each scraper on its own so one failure doesn't skip the rest
    initial_scrapers = [
        ("classes", lambda: fetch_classes(10)),
        ("hours", refresh_hours),
        ("capacities", fetch_capacities),
        ("equipment", scrape_equipment),
        ("activities", fetch_activity),
    ]
    failed = []
    for name, scrape in initial_scrapers:
        logger.info(f"Initial {name} scraping...")
        try:
            scrape()
            logger.info(f"Initial {name} scraping complete")
        except Exception as e:
            logger.error(f"Error during initial {name} scraping: {e}")
            db_session.rollback()
            failed.append(name)

    if failed:
        logger.error(f"Initial scraping finished with failures: {', '.join(failed)}")
    else:
        logger.info("All initial scraping completed successfully")
