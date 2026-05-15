from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Achievements(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    achievement_key = Column(String)
    name = Column(String)
    description = Column(String)
    icon_url = Column(String, nullable=True)
    xp_reward = Column(Integer)
    gems_reward = Column(Integer)
    category = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AnalyticsSnapshots(Base):
    __tablename__ = "analytics_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    snapshot_date = Column(String)
    game_category = Column(String)
    avg_score = Column(Float)
    avg_accuracy = Column(Float)
    avg_reaction_time_ms = Column(Integer, nullable=True)
    avg_problem_solving_speed = Column(Float, nullable=True)
    sessions_count = Column(Integer)
    total_xp_earned = Column(Integer)
    max_combo_streak = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DailyChallenges(Base):
    __tablename__ = "daily_challenges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    challenge_date = Column(String)
    game_category = Column(String)
    game_id = Column(String)
    target_score = Column(Integer)
    time_limit_seconds = Column(Integer, nullable=True)
    difficulty = Column(String)
    constraints = Column(String, nullable=True)
    completed = Column(Integer)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    gems_awarded = Column(Integer)
    xp_awarded = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameDefinitions(Base):
    __tablename__ = "game_definitions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    game_id = Column(String)
    category = Column(String)
    name = Column(String)
    description = Column(String, nullable=True)
    icon_emoji = Column(String, nullable=True)
    min_difficulty = Column(String)
    max_difficulty = Column(String)
    is_active = Column(Integer)
    sort_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameSessions(Base):
    __tablename__ = "game_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    game_category = Column(String)
    game_id = Column(String)
    score = Column(Integer)
    accuracy = Column(Float)
    duration_seconds = Column(Integer)
    difficulty = Column(String)
    xp_earned = Column(Integer)
    reaction_time_ms = Column(Integer, nullable=True)
    combo_streak = Column(Integer)
    moves_count = Column(Integer, nullable=True)
    hints_used = Column(Integer)
    level_reached = Column(Integer, nullable=True)
    is_daily_challenge = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaderboardEntries(Base):
    __tablename__ = "leaderboard_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    game_category = Column(String)
    period = Column(String)
    total_score = Column(Integer)
    games_played = Column(Integer)
    rank = Column(Integer, nullable=True)
    period_start_date = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String)
    avatar_id = Column(String, nullable=True)
    xp_total = Column(Integer)
    current_level = Column(Integer)
    login_streak = Column(Integer)
    last_login_date = Column(String, nullable=True)
    daily_gems = Column(Integer)
    is_guest = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserAchievements(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    achievement_id = Column(Integer)
    unlocked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    music_enabled = Column(Integer)
    sfx_enabled = Column(Integer)
    music_volume = Column(Float)
    sfx_volume = Column(Float)
    selected_music_track = Column(String)
    dark_mode = Column(Integer)
    reduced_motion = Column(Integer)
    control_scheme = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


