from sqlalchemy import create_engine, Column, Integer, Float, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Define database file path
DATABASE_URL = "sqlite:///jobs.db"

# Create engine and base
engine = create_engine(DATABASE_URL, echo=True)

Base = declarative_base()

# Create a session factory
Session = sessionmaker(bind=engine)

# Define JobRequest model
class JobRequest(Base):
    __tablename__ = "job_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    description = Column(String, nullable=False)
    completed = Column(String, default='False')  # Set a default value for completed

# Create database and tables
Base.metadata.create_all(engine)

# Optional: Function to add a job request
def add_job_request(latitude, longitude, description, completed='False'):
    session = Session()  # Create a new session
    new_job = JobRequest(latitude=latitude, longitude=longitude, description=description, completed=completed)
    session.add(new_job)
    session.commit()
    session.close()  # Close the session

# Example usage
if __name__ == "__main__":
    # Add a sample job request
    add_job_request(37.7749, -122.4194, "Sample job description")
