from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.config import settings

Base = declarative_base()


class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    file_path = Column(String)
    file_type = Column(String)
    upload_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="processing")  # processing, completed, failed
    meta_data = Column('metadata', JSON, nullable=True)  # Use 'metadata' as DB column name


class Analysis(Base):
    __tablename__ = "analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, index=True)
    analysis_type = Column(String)  # risk, compliance, summary
    content = Column(Text)
    confidence_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    meta_data = Column('metadata', JSON, nullable=True)  # Use 'metadata' as DB column name


class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, index=True)
    alert_type = Column(String)  # risk, compliance, anomaly
    severity = Column(String)  # low, medium, high, critical
    message = Column(Text)
    confidence = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved = Column(String, default="false")


# Database session
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


async def init_db():
    """Initialize database tables"""
    try:
        # Debug: Print connection info (without password)
        db_url_safe = settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else settings.DATABASE_URL
        print(f"Attempting database connection to: ...@{db_url_safe}")
        
        Base.metadata.create_all(bind=engine)
        print("✅ Database initialized successfully")
    except Exception as e:
        error_msg = str(e)
        print(f"⚠️  Warning: Database initialization failed: {error_msg}")
        
        # Provide helpful diagnostics
        if "password authentication failed" in error_msg.lower():
            print("\n🔍 Troubleshooting password authentication:")
            print("   1. Verify your PostgreSQL password:")
            print("      psql -U postgres -h localhost")
            print("   2. Check your .env file location (should be in backend/ directory)")
            print("   3. Verify DATABASE_URL format:")
            print("      DATABASE_URL=postgresql://username:password@host:port/database")
            print("   4. Try using 127.0.0.1 instead of localhost:")
            print("      DATABASE_URL=postgresql://postgres:password@127.0.0.1:5432/finsage")
            print("   5. Check for whitespace or special characters in password")
        elif "could not connect" in error_msg.lower() or "connection refused" in error_msg.lower():
            print("\n🔍 PostgreSQL might not be running or accessible")
            print("   1. Check if PostgreSQL service is running")
            print("   2. Verify port 5432 is correct")
        
        print("\n📝 The application will continue but database features will not work.")
        print(f"   Current DATABASE_URL: ...@{db_url_safe}")


def get_db():
    """Database dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

