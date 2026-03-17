"""
SQLAlchemy ORM models for Personal Finance App database schema
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from src.config import DATABASE_URL, DB_ECHO

# Create base class for models
Base = declarative_base()

# ============================================================================
# DATABASE MODELS (7 Core Tables)
# ============================================================================

class Account(Base):
    """
    Tracks user's bank accounts and credit cards.
    Stores metadata about each account for easy navigation.
    """
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True)
    account_name = Column(String(100), nullable=False, unique=True)  # e.g., "Checking", "Credit Card 1"
    account_type = Column(String(50), nullable=False)  # "bank" | "credit_card" | "investment"
    currency = Column(String(3), default="INR")  # Fixed to Indian Rupees
    account_file_path = Column(String(255), nullable=True)  # Path to stored statement files
    created_at = Column(DateTime, default=datetime.utcnow)
    last_import_date = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    
    # Relationships
    transactions = relationship("Transaction", back_populates="account", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Account(id={self.id}, name='{self.account_name}', type='{self.account_type}')>"


class Transaction(Base):
    """
    Core transaction records extracted and normalized from bank statements.
    Pillar 1: Strong normalization ensures clean data flows through pipeline.
    """
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey('accounts.id'), nullable=False)
    date = Column(DateTime, nullable=False)
    amount = Column(Float, nullable=False)  # +/- for income/expense
    description = Column(String(255), nullable=False)  # Raw description from statement
    merchant = Column(String(150), nullable=True)  # Extracted/cleaned merchant name
    location = Column(String(150), nullable=True)  # Extracted city/state if available
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=True)
    user_confirmed_category = Column(Boolean, default=False)  # True if user manually set category
    ai_confidence_score = Column(Float, default=0.0)  # 0-100, how confident is AI about category
    created_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    source_file = Column(String(255), nullable=True)  # Which statement file this came from
    
    # Relationships
    account = relationship("Account", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")
    
    # Indices for faster queries
    __table_args__ = (
        Index('idx_account_id_date', 'account_id', 'date'),
        Index('idx_category_id', 'category_id'),
        Index('idx_date', 'date'),
    )
    
    def __repr__(self):
        return f"<Transaction(id={self.id}, date={self.date}, amount={self.amount}, merchant='{self.merchant}')>"


class Category(Base):
    """
    Expense/income categories for organization.
    Pillar 2: Categorization - both pre-defined and user-custom.
    """
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)  # e.g., "Food & Dining"
    type = Column(String(20), nullable=False)  # "expense" | "income" | "transfer"
    is_custom = Column(Boolean, default=False)  # False for pre-defined, True for user-created
    description = Column(Text, nullable=True)  # Helper text for user
    emoji = Column(String(10), nullable=True)  # 🍔 for easy UI identification
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    transactions = relationship("Transaction", back_populates="category")
    goals = relationship("SpendingGoal", back_populates="category", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}', type='{self.type}')>"


class UserContext(Base):
    """
    Journal entries, goals, concerns, and reflections.
    Pillar 3: Finance Journaling - user's financial context for AI optimization.
    Sensitive entries can be encrypted at rest.
    """
    __tablename__ = 'user_context'
    
    id = Column(Integer, primary_key=True)
    context_type = Column(String(50), nullable=False)  # "journal_entry" | "goal" | "concern" | "note"
    content = Column(Text, nullable=False)  # User's freeform text
    associated_category_id = Column(Integer, ForeignKey('categories.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_encrypted = Column(Boolean, default=False)  # Sensitive data flag
    tags = Column(Text, nullable=True)  # Comma-separated tags: "urgent,health-related"
    
    def __repr__(self):
        return f"<UserContext(id={self.id}, type='{self.context_type}', encrypted={self.is_encrypted})>"


class SpendingGoal(Base):
    """
    Budget targets and financial goals.
    Pillar 2: Budget tracking and goal management.
    """
    __tablename__ = 'spending_goals'
    
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    target_amount = Column(Float, nullable=False)  # e.g., 300.0 for $300 budget
    period = Column(String(20), nullable=False)  # "monthly" | "quarterly" | "yearly"
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    category = relationship("Category", back_populates="goals")
    
    def __repr__(self):
        return f"<SpendingGoal(id={self.id}, category_id={self.category_id}, target={self.target_amount})>"


class CategoryMapping(Base):
    """
    Machine learning feedback loop for improved categorization.
    Pillar 2: Stores patterns learned from user feedback to improve AI accuracy over time.
    """
    __tablename__ = 'category_mappings'
    
    id = Column(Integer, primary_key=True)
    transaction_description_pattern = Column(String(255), nullable=False)  # Substring/regex pattern
    predicted_category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    accuracy_score = Column(Float, default=0.0)  # 0-100% accuracy
    num_times_correct = Column(Integer, default=0)  # Times AI prediction matched user
    num_times_incorrect = Column(Integer, default=0)  # Times user overrode AI prediction
    created_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<CategoryMapping(pattern='{self.transaction_description_pattern}', accuracy={self.accuracy_score}%)>"


class OllamaResponseCache(Base):
    """
    Cache for Ollama categorization responses to reduce API calls.
    Pillar 2: Performance optimization for AI engine.
    """
    __tablename__ = 'ollama_response_cache'
    
    id = Column(Integer, primary_key=True)
    query_hash = Column(String(64), nullable=False, unique=True)  # MD5 hash of transaction
    response = Column(String(100), nullable=False)  # Category name
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)  # TTL for cache expiry
    
    __table_args__ = (
        Index('idx_query_hash', 'query_hash'),
        Index('idx_expires_at', 'expires_at'),
    )
    
    def __repr__(self):
        return f"<OllamaResponseCache(query_hash={self.query_hash}, response='{self.response}')>"


# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def init_db():
    """Initialize database and create all tables."""
    engine = create_engine(DATABASE_URL, echo=DB_ECHO)
    Base.metadata.create_all(engine)
    return engine


def get_session():
    """Get a new database session."""
    engine = create_engine(DATABASE_URL, echo=DB_ECHO)
    Session = sessionmaker(bind=engine)
    return Session()


def init_predefined_categories():
    """Insert pre-defined categories into database if not already present."""
    from src.config import PREDEFINED_CATEGORIES
    
    session = get_session()
    
    for category_type, categories_list in PREDEFINED_CATEGORIES.items():
        for name, emoji in categories_list:
            # Check if category already exists
            existing = session.query(Category).filter_by(name=name).first()
            if not existing:
                category = Category(
                    name=name,
                    type=category_type,
                    is_custom=False,
                    emoji=emoji,
                    description=f"Pre-defined {category_type} category"
                )
                session.add(category)
    
    session.commit()
    session.close()


# ============================================================================
# INITIALIZATION ON IMPORT
# ============================================================================

if __name__ == "__main__":
    print("Initializing database...")
    engine = init_db()
    print(f"✓ Database initialized at {DATABASE_URL}")
    
    print("Inserting pre-defined categories...")
    init_predefined_categories()
    print("✓ Pre-defined categories inserted")
