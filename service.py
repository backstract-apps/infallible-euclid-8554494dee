from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.Achievements)

    achievements_all = query.all()
    achievements_all = (
        [new_data.to_dict() for new_data in achievements_all]
        if achievements_all
        else achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_all": achievements_all},
    }
    return res


async def get_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    achievements_one = query.first()

    achievements_one = (
        (
            achievements_one.to_dict()
            if hasattr(achievements_one, "to_dict")
            else vars(achievements_one)
        )
        if achievements_one
        else achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_one": achievements_one},
    }
    return res


async def post_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievements,
):
    achievement_key: str = raw_data.achievement_key
    name: str = raw_data.name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    xp_reward: Union[int, float] = raw_data.xp_reward
    gems_reward: Union[int, float] = raw_data.gems_reward
    category: str = raw_data.category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "category": category,
        "icon_url": icon_url,
        "xp_reward": xp_reward,
        "description": description,
        "gems_reward": gems_reward,
        "created_at_dt": created_at_dt,
        "achievement_key": achievement_key,
    }
    new_achievements = models.Achievements(**record_to_be_added)
    db.add(new_achievements)
    db.commit()
    db.refresh(new_achievements)
    achievements_inserted_record = new_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_inserted_record": achievements_inserted_record},
    }
    return res


async def put_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementsId,
):
    id: str = raw_data.id
    achievement_key: str = raw_data.achievement_key
    name: str = raw_data.name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    xp_reward: Union[int, float] = raw_data.xp_reward
    gems_reward: Union[int, float] = raw_data.gems_reward
    category: str = raw_data.category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))
    achievements_edited_record = query.first()

    if achievements_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "category": category,
            "icon_url": icon_url,
            "xp_reward": xp_reward,
            "description": description,
            "gems_reward": gems_reward,
            "created_at_dt": created_at_dt,
            "achievement_key": achievement_key,
        }.items():
            setattr(achievements_edited_record, key, value)

        db.commit()

        db.refresh(achievements_edited_record)

        achievements_edited_record = (
            achievements_edited_record.to_dict()
            if hasattr(achievements_edited_record, "to_dict")
            else vars(achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_edited_record": achievements_edited_record},
    }
    return res


async def delete_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievements_deleted = record_to_delete.to_dict()
    else:
        achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_deleted": achievements_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def get_game_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.GameSessions)

    game_sessions_all = query.all()
    game_sessions_all = (
        [new_data.to_dict() for new_data in game_sessions_all]
        if game_sessions_all
        else game_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_all": game_sessions_all},
    }
    return res


async def get_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    game_sessions_one = query.first()

    game_sessions_one = (
        (
            game_sessions_one.to_dict()
            if hasattr(game_sessions_one, "to_dict")
            else vars(game_sessions_one)
        )
        if game_sessions_one
        else game_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_one": game_sessions_one},
    }
    return res


async def post_game_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    game_category: str = raw_data.game_category
    game_id: str = raw_data.game_id
    score: Union[int, float] = raw_data.score
    accuracy: float = raw_data.accuracy
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    difficulty: str = raw_data.difficulty
    xp_earned: Union[int, float] = raw_data.xp_earned
    reaction_time_ms: Union[int, float] = raw_data.reaction_time_ms
    combo_streak: Union[int, float] = raw_data.combo_streak
    moves_count: Union[int, float] = raw_data.moves_count
    hints_used: Union[int, float] = raw_data.hints_used
    level_reached: Union[int, float] = raw_data.level_reached
    is_daily_challenge: Union[int, float] = raw_data.is_daily_challenge
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "game_id": game_id,
        "user_id": user_id,
        "accuracy": accuracy,
        "xp_earned": xp_earned,
        "difficulty": difficulty,
        "hints_used": hints_used,
        "moves_count": moves_count,
        "combo_streak": combo_streak,
        "created_at_dt": created_at_dt,
        "game_category": game_category,
        "level_reached": level_reached,
        "duration_seconds": duration_seconds,
        "reaction_time_ms": reaction_time_ms,
        "is_daily_challenge": is_daily_challenge,
    }
    new_game_sessions = models.GameSessions(**record_to_be_added)
    db.add(new_game_sessions)
    db.commit()
    db.refresh(new_game_sessions)
    game_sessions_inserted_record = new_game_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_inserted_record": game_sessions_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_game_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    game_category: str = raw_data.game_category
    game_id: str = raw_data.game_id
    score: Union[int, float] = raw_data.score
    accuracy: float = raw_data.accuracy
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    difficulty: str = raw_data.difficulty
    xp_earned: Union[int, float] = raw_data.xp_earned
    reaction_time_ms: Union[int, float] = raw_data.reaction_time_ms
    combo_streak: Union[int, float] = raw_data.combo_streak
    moves_count: Union[int, float] = raw_data.moves_count
    hints_used: Union[int, float] = raw_data.hints_used
    level_reached: Union[int, float] = raw_data.level_reached
    is_daily_challenge: Union[int, float] = raw_data.is_daily_challenge
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))
    game_sessions_edited_record = query.first()

    if game_sessions_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "game_id": game_id,
            "user_id": user_id,
            "accuracy": accuracy,
            "xp_earned": xp_earned,
            "difficulty": difficulty,
            "hints_used": hints_used,
            "moves_count": moves_count,
            "combo_streak": combo_streak,
            "created_at_dt": created_at_dt,
            "game_category": game_category,
            "level_reached": level_reached,
            "duration_seconds": duration_seconds,
            "reaction_time_ms": reaction_time_ms,
            "is_daily_challenge": is_daily_challenge,
        }.items():
            setattr(game_sessions_edited_record, key, value)

        db.commit()

        db.refresh(game_sessions_edited_record)

        game_sessions_edited_record = (
            game_sessions_edited_record.to_dict()
            if hasattr(game_sessions_edited_record, "to_dict")
            else vars(game_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_edited_record": game_sessions_edited_record},
    }
    return res


async def delete_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_sessions_deleted = record_to_delete.to_dict()
    else:
        game_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_deleted": game_sessions_deleted},
    }
    return res


async def get_game_definitions(
    request: Request,
    db: Session,
):

    query = db.query(models.GameDefinitions)

    game_definitions_all = query.all()
    game_definitions_all = (
        [new_data.to_dict() for new_data in game_definitions_all]
        if game_definitions_all
        else game_definitions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_definitions_all": game_definitions_all},
    }
    return res


async def get_game_definitions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameDefinitions)
    query = query.filter(and_(models.GameDefinitions.id == id))

    game_definitions_one = query.first()

    game_definitions_one = (
        (
            game_definitions_one.to_dict()
            if hasattr(game_definitions_one, "to_dict")
            else vars(game_definitions_one)
        )
        if game_definitions_one
        else game_definitions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_definitions_one": game_definitions_one},
    }
    return res


async def get_analytics_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.AnalyticsSnapshots)

    analytics_snapshots_all = query.all()
    analytics_snapshots_all = (
        [new_data.to_dict() for new_data in analytics_snapshots_all]
        if analytics_snapshots_all
        else analytics_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_snapshots_all": analytics_snapshots_all},
    }
    return res


async def get_analytics_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsSnapshots)
    query = query.filter(and_(models.AnalyticsSnapshots.id == id))

    analytics_snapshots_one = query.first()

    analytics_snapshots_one = (
        (
            analytics_snapshots_one.to_dict()
            if hasattr(analytics_snapshots_one, "to_dict")
            else vars(analytics_snapshots_one)
        )
        if analytics_snapshots_one
        else analytics_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_snapshots_one": analytics_snapshots_one},
    }
    return res


async def post_analytics_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostAnalyticsSnapshots,
):
    user_id: Union[int, float] = raw_data.user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    game_category: str = raw_data.game_category
    avg_score: float = raw_data.avg_score
    avg_accuracy: float = raw_data.avg_accuracy
    avg_reaction_time_ms: Union[int, float] = raw_data.avg_reaction_time_ms
    avg_problem_solving_speed: float = raw_data.avg_problem_solving_speed
    sessions_count: Union[int, float] = raw_data.sessions_count
    total_xp_earned: Union[int, float] = raw_data.total_xp_earned
    max_combo_streak: Union[int, float] = raw_data.max_combo_streak
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "avg_score": avg_score,
        "avg_accuracy": avg_accuracy,
        "created_at_dt": created_at_dt,
        "game_category": game_category,
        "snapshot_date": snapshot_date,
        "sessions_count": sessions_count,
        "total_xp_earned": total_xp_earned,
        "max_combo_streak": max_combo_streak,
        "avg_reaction_time_ms": avg_reaction_time_ms,
        "avg_problem_solving_speed": avg_problem_solving_speed,
    }
    new_analytics_snapshots = models.AnalyticsSnapshots(**record_to_be_added)
    db.add(new_analytics_snapshots)
    db.commit()
    db.refresh(new_analytics_snapshots)
    analytics_snapshots_inserted_record = new_analytics_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "analytics_snapshots_inserted_record": analytics_snapshots_inserted_record
        },
    }
    return res


async def put_analytics_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAnalyticsSnapshotsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    game_category: str = raw_data.game_category
    avg_score: float = raw_data.avg_score
    avg_accuracy: float = raw_data.avg_accuracy
    avg_reaction_time_ms: Union[int, float] = raw_data.avg_reaction_time_ms
    avg_problem_solving_speed: float = raw_data.avg_problem_solving_speed
    sessions_count: Union[int, float] = raw_data.sessions_count
    total_xp_earned: Union[int, float] = raw_data.total_xp_earned
    max_combo_streak: Union[int, float] = raw_data.max_combo_streak
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AnalyticsSnapshots)
    query = query.filter(and_(models.AnalyticsSnapshots.id == id))
    analytics_snapshots_edited_record = query.first()

    if analytics_snapshots_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "avg_score": avg_score,
            "avg_accuracy": avg_accuracy,
            "created_at_dt": created_at_dt,
            "game_category": game_category,
            "snapshot_date": snapshot_date,
            "sessions_count": sessions_count,
            "total_xp_earned": total_xp_earned,
            "max_combo_streak": max_combo_streak,
            "avg_reaction_time_ms": avg_reaction_time_ms,
            "avg_problem_solving_speed": avg_problem_solving_speed,
        }.items():
            setattr(analytics_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(analytics_snapshots_edited_record)

        analytics_snapshots_edited_record = (
            analytics_snapshots_edited_record.to_dict()
            if hasattr(analytics_snapshots_edited_record, "to_dict")
            else vars(analytics_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "analytics_snapshots_edited_record": analytics_snapshots_edited_record
        },
    }
    return res


async def get_user_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.UserAchievements)

    user_achievements_all = query.all()
    user_achievements_all = (
        [new_data.to_dict() for new_data in user_achievements_all]
        if user_achievements_all
        else user_achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_all": user_achievements_all},
    }
    return res


async def get_user_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAchievements)
    query = query.filter(and_(models.UserAchievements.id == id))

    user_achievements_one = query.first()

    user_achievements_one = (
        (
            user_achievements_one.to_dict()
            if hasattr(user_achievements_one, "to_dict")
            else vars(user_achievements_one)
        )
        if user_achievements_one
        else user_achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_one": user_achievements_one},
    }
    return res


async def post_user_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserAchievements,
):
    user_id: Union[int, float] = raw_data.user_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "achievement_id": achievement_id,
        "unlocked_at_dt": unlocked_at_dt,
    }
    new_user_achievements = models.UserAchievements(**record_to_be_added)
    db.add(new_user_achievements)
    db.commit()
    db.refresh(new_user_achievements)
    user_achievements_inserted_record = new_user_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_achievements_inserted_record": user_achievements_inserted_record
        },
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_id: str = raw_data.avatar_id
    xp_total: Union[int, float] = raw_data.xp_total
    current_level: Union[int, float] = raw_data.current_level
    login_streak: Union[int, float] = raw_data.login_streak
    last_login_date: str = convert_to_datetime(raw_data.last_login_date)
    daily_gems: Union[int, float] = raw_data.daily_gems
    is_guest: Union[int, float] = raw_data.is_guest
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_guest": is_guest,
        "username": username,
        "xp_total": xp_total,
        "avatar_id": avatar_id,
        "daily_gems": daily_gems,
        "login_streak": login_streak,
        "created_at_dt": created_at_dt,
        "current_level": current_level,
        "updated_at_dt": updated_at_dt,
        "last_login_date": last_login_date,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_id: str = raw_data.avatar_id
    xp_total: Union[int, float] = raw_data.xp_total
    current_level: Union[int, float] = raw_data.current_level
    login_streak: Union[int, float] = raw_data.login_streak
    last_login_date: str = convert_to_datetime(raw_data.last_login_date)
    daily_gems: Union[int, float] = raw_data.daily_gems
    is_guest: Union[int, float] = raw_data.is_guest
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_guest": is_guest,
            "username": username,
            "xp_total": xp_total,
            "avatar_id": avatar_id,
            "daily_gems": daily_gems,
            "login_streak": login_streak,
            "created_at_dt": created_at_dt,
            "current_level": current_level,
            "updated_at_dt": updated_at_dt,
            "last_login_date": last_login_date,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def delete_analytics_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsSnapshots)
    query = query.filter(and_(models.AnalyticsSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        analytics_snapshots_deleted = record_to_delete.to_dict()
    else:
        analytics_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_snapshots_deleted": analytics_snapshots_deleted},
    }
    return res


async def put_user_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserAchievementsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    query = db.query(models.UserAchievements)
    query = query.filter(and_(models.UserAchievements.id == id))
    user_achievements_edited_record = query.first()

    if user_achievements_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "achievement_id": achievement_id,
            "unlocked_at_dt": unlocked_at_dt,
        }.items():
            setattr(user_achievements_edited_record, key, value)

        db.commit()

        db.refresh(user_achievements_edited_record)

        user_achievements_edited_record = (
            user_achievements_edited_record.to_dict()
            if hasattr(user_achievements_edited_record, "to_dict")
            else vars(user_achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_edited_record": user_achievements_edited_record},
    }
    return res


async def delete_user_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAchievements)
    query = query.filter(and_(models.UserAchievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_achievements_deleted = record_to_delete.to_dict()
    else:
        user_achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_deleted": user_achievements_deleted},
    }
    return res


async def get_daily_challenges(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyChallenges)

    daily_challenges_all = query.all()
    daily_challenges_all = (
        [new_data.to_dict() for new_data in daily_challenges_all]
        if daily_challenges_all
        else daily_challenges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_all": daily_challenges_all},
    }
    return res


async def get_daily_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))

    daily_challenges_one = query.first()

    daily_challenges_one = (
        (
            daily_challenges_one.to_dict()
            if hasattr(daily_challenges_one, "to_dict")
            else vars(daily_challenges_one)
        )
        if daily_challenges_one
        else daily_challenges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_one": daily_challenges_one},
    }
    return res


async def post_daily_challenges(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyChallenges,
):
    user_id: Union[int, float] = raw_data.user_id
    challenge_date: str = convert_to_datetime(raw_data.challenge_date)
    game_category: str = raw_data.game_category
    game_id: str = raw_data.game_id
    target_score: Union[int, float] = raw_data.target_score
    time_limit_seconds: Union[int, float] = raw_data.time_limit_seconds
    difficulty: str = raw_data.difficulty
    constraints: str = raw_data.constraints
    completed: Union[int, float] = raw_data.completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    gems_awarded: Union[int, float] = raw_data.gems_awarded
    xp_awarded: Union[int, float] = raw_data.xp_awarded
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "game_id": game_id,
        "user_id": user_id,
        "completed": completed,
        "difficulty": difficulty,
        "xp_awarded": xp_awarded,
        "constraints": constraints,
        "gems_awarded": gems_awarded,
        "target_score": target_score,
        "created_at_dt": created_at_dt,
        "game_category": game_category,
        "challenge_date": challenge_date,
        "completed_at_dt": completed_at_dt,
        "time_limit_seconds": time_limit_seconds,
    }
    new_daily_challenges = models.DailyChallenges(**record_to_be_added)
    db.add(new_daily_challenges)
    db.commit()
    db.refresh(new_daily_challenges)
    daily_challenges_inserted_record = new_daily_challenges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_inserted_record": daily_challenges_inserted_record},
    }
    return res


async def put_daily_challenges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyChallengesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    challenge_date: str = convert_to_datetime(raw_data.challenge_date)
    game_category: str = raw_data.game_category
    game_id: str = raw_data.game_id
    target_score: Union[int, float] = raw_data.target_score
    time_limit_seconds: Union[int, float] = raw_data.time_limit_seconds
    difficulty: str = raw_data.difficulty
    constraints: str = raw_data.constraints
    completed: Union[int, float] = raw_data.completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    gems_awarded: Union[int, float] = raw_data.gems_awarded
    xp_awarded: Union[int, float] = raw_data.xp_awarded
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))
    daily_challenges_edited_record = query.first()

    if daily_challenges_edited_record:
        for key, value in {
            "id": id,
            "game_id": game_id,
            "user_id": user_id,
            "completed": completed,
            "difficulty": difficulty,
            "xp_awarded": xp_awarded,
            "constraints": constraints,
            "gems_awarded": gems_awarded,
            "target_score": target_score,
            "created_at_dt": created_at_dt,
            "game_category": game_category,
            "challenge_date": challenge_date,
            "completed_at_dt": completed_at_dt,
            "time_limit_seconds": time_limit_seconds,
        }.items():
            setattr(daily_challenges_edited_record, key, value)

        db.commit()

        db.refresh(daily_challenges_edited_record)

        daily_challenges_edited_record = (
            daily_challenges_edited_record.to_dict()
            if hasattr(daily_challenges_edited_record, "to_dict")
            else vars(daily_challenges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_edited_record": daily_challenges_edited_record},
    }
    return res


async def delete_daily_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_challenges_deleted = record_to_delete.to_dict()
    else:
        daily_challenges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_deleted": daily_challenges_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """5GVD0pEMLKN03CL2L1U8vv2MoDmZaUhcGiqto17QaaM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_user_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSettings)

    user_settings_all = query.all()
    user_settings_all = (
        [new_data.to_dict() for new_data in user_settings_all]
        if user_settings_all
        else user_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_all": user_settings_all},
    }
    return res


async def get_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    user_settings_one = query.first()

    user_settings_one = (
        (
            user_settings_one.to_dict()
            if hasattr(user_settings_one, "to_dict")
            else vars(user_settings_one)
        )
        if user_settings_one
        else user_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_one": user_settings_one},
    }
    return res


async def post_user_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    music_enabled: Union[int, float] = raw_data.music_enabled
    sfx_enabled: Union[int, float] = raw_data.sfx_enabled
    music_volume: float = raw_data.music_volume
    sfx_volume: float = raw_data.sfx_volume
    selected_music_track: str = raw_data.selected_music_track
    dark_mode: Union[int, float] = raw_data.dark_mode
    reduced_motion: Union[int, float] = raw_data.reduced_motion
    control_scheme: str = raw_data.control_scheme
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "dark_mode": dark_mode,
        "sfx_volume": sfx_volume,
        "sfx_enabled": sfx_enabled,
        "music_volume": music_volume,
        "created_at_dt": created_at_dt,
        "music_enabled": music_enabled,
        "updated_at_dt": updated_at_dt,
        "control_scheme": control_scheme,
        "reduced_motion": reduced_motion,
        "selected_music_track": selected_music_track,
    }
    new_user_settings = models.UserSettings(**record_to_be_added)
    db.add(new_user_settings)
    db.commit()
    db.refresh(new_user_settings)
    user_settings_inserted_record = new_user_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_inserted_record": user_settings_inserted_record},
    }
    return res


async def put_user_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    music_enabled: Union[int, float] = raw_data.music_enabled
    sfx_enabled: Union[int, float] = raw_data.sfx_enabled
    music_volume: float = raw_data.music_volume
    sfx_volume: float = raw_data.sfx_volume
    selected_music_track: str = raw_data.selected_music_track
    dark_mode: Union[int, float] = raw_data.dark_mode
    reduced_motion: Union[int, float] = raw_data.reduced_motion
    control_scheme: str = raw_data.control_scheme
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))
    user_settings_edited_record = query.first()

    if user_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "dark_mode": dark_mode,
            "sfx_volume": sfx_volume,
            "sfx_enabled": sfx_enabled,
            "music_volume": music_volume,
            "created_at_dt": created_at_dt,
            "music_enabled": music_enabled,
            "updated_at_dt": updated_at_dt,
            "control_scheme": control_scheme,
            "reduced_motion": reduced_motion,
            "selected_music_track": selected_music_track,
        }.items():
            setattr(user_settings_edited_record, key, value)

        db.commit()

        db.refresh(user_settings_edited_record)

        user_settings_edited_record = (
            user_settings_edited_record.to_dict()
            if hasattr(user_settings_edited_record, "to_dict")
            else vars(user_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_edited_record": user_settings_edited_record},
    }
    return res


async def delete_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_settings_deleted = record_to_delete.to_dict()
    else:
        user_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_deleted": user_settings_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """5GVD0pEMLKN03CL2L1U8vv2MoDmZaUhcGiqto17QaaM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_game_definitions(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameDefinitions,
):
    game_id: str = raw_data.game_id
    category: str = raw_data.category
    name: str = raw_data.name
    description: str = raw_data.description
    icon_emoji: str = raw_data.icon_emoji
    min_difficulty: str = raw_data.min_difficulty
    max_difficulty: str = raw_data.max_difficulty
    is_active: Union[int, float] = raw_data.is_active
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "game_id": game_id,
        "category": category,
        "is_active": is_active,
        "icon_emoji": icon_emoji,
        "sort_order": sort_order,
        "description": description,
        "created_at_dt": created_at_dt,
        "max_difficulty": max_difficulty,
        "min_difficulty": min_difficulty,
    }
    new_game_definitions = models.GameDefinitions(**record_to_be_added)
    db.add(new_game_definitions)
    db.commit()
    db.refresh(new_game_definitions)
    game_definitions_inserted_record = new_game_definitions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_definitions_inserted_record": game_definitions_inserted_record},
    }
    return res


async def put_game_definitions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameDefinitionsId,
):
    id: str = raw_data.id
    game_id: str = raw_data.game_id
    category: str = raw_data.category
    name: str = raw_data.name
    description: str = raw_data.description
    icon_emoji: str = raw_data.icon_emoji
    min_difficulty: str = raw_data.min_difficulty
    max_difficulty: str = raw_data.max_difficulty
    is_active: Union[int, float] = raw_data.is_active
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameDefinitions)
    query = query.filter(and_(models.GameDefinitions.id == id))
    game_definitions_edited_record = query.first()

    if game_definitions_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "game_id": game_id,
            "category": category,
            "is_active": is_active,
            "icon_emoji": icon_emoji,
            "sort_order": sort_order,
            "description": description,
            "created_at_dt": created_at_dt,
            "max_difficulty": max_difficulty,
            "min_difficulty": min_difficulty,
        }.items():
            setattr(game_definitions_edited_record, key, value)

        db.commit()

        db.refresh(game_definitions_edited_record)

        game_definitions_edited_record = (
            game_definitions_edited_record.to_dict()
            if hasattr(game_definitions_edited_record, "to_dict")
            else vars(game_definitions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_definitions_edited_record": game_definitions_edited_record},
    }
    return res


async def delete_game_definitions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameDefinitions)
    query = query.filter(and_(models.GameDefinitions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_definitions_deleted = record_to_delete.to_dict()
    else:
        game_definitions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_definitions_deleted": game_definitions_deleted},
    }
    return res


async def get_leaderboard_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardEntries)

    leaderboard_entries_all = query.all()
    leaderboard_entries_all = (
        [new_data.to_dict() for new_data in leaderboard_entries_all]
        if leaderboard_entries_all
        else leaderboard_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_all": leaderboard_entries_all},
    }
    return res


async def get_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    leaderboard_entries_one = query.first()

    leaderboard_entries_one = (
        (
            leaderboard_entries_one.to_dict()
            if hasattr(leaderboard_entries_one, "to_dict")
            else vars(leaderboard_entries_one)
        )
        if leaderboard_entries_one
        else leaderboard_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_one": leaderboard_entries_one},
    }
    return res


async def post_leaderboard_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    game_category: str = raw_data.game_category
    period: str = raw_data.period
    total_score: Union[int, float] = raw_data.total_score
    games_played: Union[int, float] = raw_data.games_played
    rank: Union[int, float] = raw_data.rank
    period_start_date: str = convert_to_datetime(raw_data.period_start_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rank": rank,
        "period": period,
        "user_id": user_id,
        "total_score": total_score,
        "games_played": games_played,
        "created_at_dt": created_at_dt,
        "game_category": game_category,
        "updated_at_dt": updated_at_dt,
        "period_start_date": period_start_date,
    }
    new_leaderboard_entries = models.LeaderboardEntries(**record_to_be_added)
    db.add(new_leaderboard_entries)
    db.commit()
    db.refresh(new_leaderboard_entries)
    leaderboard_entries_inserted_record = new_leaderboard_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_inserted_record": leaderboard_entries_inserted_record
        },
    }
    return res


async def put_leaderboard_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    game_category: str = raw_data.game_category
    period: str = raw_data.period
    total_score: Union[int, float] = raw_data.total_score
    games_played: Union[int, float] = raw_data.games_played
    rank: Union[int, float] = raw_data.rank
    period_start_date: str = convert_to_datetime(raw_data.period_start_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))
    leaderboard_entries_edited_record = query.first()

    if leaderboard_entries_edited_record:
        for key, value in {
            "id": id,
            "rank": rank,
            "period": period,
            "user_id": user_id,
            "total_score": total_score,
            "games_played": games_played,
            "created_at_dt": created_at_dt,
            "game_category": game_category,
            "updated_at_dt": updated_at_dt,
            "period_start_date": period_start_date,
        }.items():
            setattr(leaderboard_entries_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_entries_edited_record)

        leaderboard_entries_edited_record = (
            leaderboard_entries_edited_record.to_dict()
            if hasattr(leaderboard_entries_edited_record, "to_dict")
            else vars(leaderboard_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_edited_record": leaderboard_entries_edited_record
        },
    }
    return res


async def delete_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_entries_deleted = record_to_delete.to_dict()
    else:
        leaderboard_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_deleted": leaderboard_entries_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW00Mzg2ODdAeW9wbWFpbC5jb20iLCAidXNlcl9pZCI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEzIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc3OTQ0OTk5NSwgImV4cGlyeV90aW1lIjogMTc3OTQ0OTk5NX1HxikgLNOsx5Oxw0fE2quOimsGab4f50fwoL-IWlgXzVn1qa_etUcXB8LX0JCLE4Y4f6MLAV5nJWszk55O6v8B",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_5a54212c2162434e85bfed84a4214f70",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """5GVD0pEMLKN03CL2L1U8vv2MoDmZaUhcGiqto17QaaM=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
