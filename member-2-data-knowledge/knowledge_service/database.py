from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from knowledge_service.config import DATABASE_URL

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Source(Base):
    __tablename__ = "sources"

    id = Column(String, primary_key=True, index=True)
    file_name = Column(String, nullable=False)
    source_type = Column(String, nullable=False)  # pdf, image, csv, excel, url
    source_url = Column(String, nullable=True)
    page_count = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    extracted_fields = relationship("ExtractedField", back_populates="source")
    traceability_records = relationship("TraceabilityRecord", back_populates="source")

class Product(Base):
    __tablename__ = "products"

    id = Column(String, primary_key=True, index=True)
    product_name = Column(String, nullable=False)
    brand = Column(String, nullable=False, index=True)
    category = Column(String, nullable=False, index=True)
    sku = Column(String, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    extracted_fields = relationship("ExtractedField", back_populates="product", cascade="all, delete-orphan")
    traceability_records = relationship("TraceabilityRecord", back_populates="product", cascade="all, delete-orphan")

class ExtractedField(Base):
    __tablename__ = "extracted_fields"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    product_id = Column(String, ForeignKey("products.id"), nullable=False)
    field_name = Column(String, nullable=False)
    field_value = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    source_id = Column(String, ForeignKey("sources.id"), nullable=False)
    auto_approved = Column(Boolean, default=False)
    review_required = Column(Boolean, default=False)
    review_time = Column(Float, default=0.0)  # Time in seconds for AI/human review
    manual_time = Column(Float, default=0.0)  # Reference time in seconds for manual processing
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="extracted_fields")
    source = relationship("Source", back_populates="extracted_fields")
    traceability_records = relationship("TraceabilityRecord", back_populates="extracted_field", cascade="all, delete-orphan")

class TraceabilityRecord(Base):
    __tablename__ = "traceability_records"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    product_id = Column(String, ForeignKey("products.id"), nullable=False)
    field_id = Column(Integer, ForeignKey("extracted_fields.id"), nullable=False)
    source_id = Column(String, ForeignKey("sources.id"), nullable=False)
    page_number = Column(Integer, nullable=True)
    snippet = Column(String, nullable=True)
    bbox_x1 = Column(Float, nullable=True)
    bbox_y1 = Column(Float, nullable=True)
    bbox_x2 = Column(Float, nullable=True)
    bbox_y2 = Column(Float, nullable=True)
    source_location = Column(String, nullable=True)  # Store JSON or formatted string e.g. "row:5,col:2", "sheet:Sheet1,cell:A4", "section:specification"
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="traceability_records")
    source = relationship("Source", back_populates="traceability_records")
    extracted_field = relationship("ExtractedField", back_populates="traceability_records")

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
