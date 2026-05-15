from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Achievements(BaseModel):
    achievement_key: str
    name: str
    description: str
    icon_url: Optional[str]=None
    xp_reward: int
    gems_reward: int
    category: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAchievements(BaseModel):
    achievement_key: str
    name: str
    description: str
    icon_url: Optional[str]=None
    xp_reward: int
    gems_reward: int
    category: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AnalyticsSnapshots(BaseModel):
    user_id: int
    snapshot_date: str
    game_category: str
    avg_score: float
    avg_accuracy: float
    avg_reaction_time_ms: Optional[Union[int, float]]=None
    avg_problem_solving_speed: Optional[float]=None
    sessions_count: int
    total_xp_earned: int
    max_combo_streak: int
    created_at_dt: Optional[Any]=None


class ReadAnalyticsSnapshots(BaseModel):
    user_id: int
    snapshot_date: str
    game_category: str
    avg_score: float
    avg_accuracy: float
    avg_reaction_time_ms: Optional[Union[int, float]]=None
    avg_problem_solving_speed: Optional[float]=None
    sessions_count: int
    total_xp_earned: int
    max_combo_streak: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyChallenges(BaseModel):
    user_id: int
    challenge_date: str
    game_category: str
    game_id: str
    target_score: int
    time_limit_seconds: Optional[Union[int, float]]=None
    difficulty: str
    constraints: Optional[str]=None
    completed: int
    completed_at_dt: Optional[Any]=None
    gems_awarded: int
    xp_awarded: int
    created_at_dt: Optional[Any]=None


class ReadDailyChallenges(BaseModel):
    user_id: int
    challenge_date: str
    game_category: str
    game_id: str
    target_score: int
    time_limit_seconds: Optional[Union[int, float]]=None
    difficulty: str
    constraints: Optional[str]=None
    completed: int
    completed_at_dt: Optional[Any]=None
    gems_awarded: int
    xp_awarded: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameDefinitions(BaseModel):
    game_id: str
    category: str
    name: str
    description: Optional[str]=None
    icon_emoji: Optional[str]=None
    min_difficulty: str
    max_difficulty: str
    is_active: int
    sort_order: int
    created_at_dt: Optional[Any]=None


class ReadGameDefinitions(BaseModel):
    game_id: str
    category: str
    name: str
    description: Optional[str]=None
    icon_emoji: Optional[str]=None
    min_difficulty: str
    max_difficulty: str
    is_active: int
    sort_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameSessions(BaseModel):
    user_id: int
    game_category: str
    game_id: str
    score: int
    accuracy: float
    duration_seconds: int
    difficulty: str
    xp_earned: int
    reaction_time_ms: Optional[Union[int, float]]=None
    combo_streak: int
    moves_count: Optional[Union[int, float]]=None
    hints_used: int
    level_reached: Optional[Union[int, float]]=None
    is_daily_challenge: int
    created_at_dt: Optional[Any]=None


class ReadGameSessions(BaseModel):
    user_id: int
    game_category: str
    game_id: str
    score: int
    accuracy: float
    duration_seconds: int
    difficulty: str
    xp_earned: int
    reaction_time_ms: Optional[Union[int, float]]=None
    combo_streak: int
    moves_count: Optional[Union[int, float]]=None
    hints_used: int
    level_reached: Optional[Union[int, float]]=None
    is_daily_challenge: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaderboardEntries(BaseModel):
    user_id: int
    game_category: str
    period: str
    total_score: int
    games_played: int
    rank: Optional[Union[int, float]]=None
    period_start_date: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLeaderboardEntries(BaseModel):
    user_id: int
    game_category: str
    period: str
    total_score: int
    games_played: int
    rank: Optional[Union[int, float]]=None
    period_start_date: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    username: str
    avatar_id: Optional[str]=None
    xp_total: int
    current_level: int
    login_streak: int
    last_login_date: Optional[str]=None
    daily_gems: int
    is_guest: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    username: str
    avatar_id: Optional[str]=None
    xp_total: int
    current_level: int
    login_streak: int
    last_login_date: Optional[str]=None
    daily_gems: int
    is_guest: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserAchievements(BaseModel):
    user_id: int
    achievement_id: int
    unlocked_at_dt: Optional[Any]=None


class ReadUserAchievements(BaseModel):
    user_id: int
    achievement_id: int
    unlocked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSettings(BaseModel):
    user_id: int
    music_enabled: int
    sfx_enabled: int
    music_volume: float
    sfx_volume: float
    selected_music_track: str
    dark_mode: int
    reduced_motion: int
    control_scheme: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserSettings(BaseModel):
    user_id: int
    music_enabled: int
    sfx_enabled: int
    music_volume: float
    sfx_volume: float
    selected_music_track: str
    dark_mode: int
    reduced_motion: int
    control_scheme: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostAchievements(BaseModel):
    achievement_key: str = Field(..., max_length=100)
    name: str = Field(..., max_length=150)
    description: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    xp_reward: Union[int, float] = Field(...)
    gems_reward: Union[int, float] = Field(...)
    category: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    achievement_key: str = Field(..., max_length=100)
    name: str = Field(..., max_length=150)
    description: str = Field(..., max_length=100)
    icon_url: Optional[str]=None
    xp_reward: Union[int, float] = Field(...)
    gems_reward: Union[int, float] = Field(...)
    category: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    game_category: str = Field(..., max_length=50)
    game_id: str = Field(..., max_length=100)
    score: Union[int, float] = Field(...)
    accuracy: Any = Field(...)
    duration_seconds: Union[int, float] = Field(...)
    difficulty: str = Field(..., max_length=20)
    xp_earned: Union[int, float] = Field(...)
    reaction_time_ms: Optional[Union[int, float]]=None
    combo_streak: Union[int, float] = Field(...)
    moves_count: Optional[Union[int, float]]=None
    hints_used: Union[int, float] = Field(...)
    level_reached: Optional[Union[int, float]]=None
    is_daily_challenge: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    game_category: str = Field(..., max_length=50)
    game_id: str = Field(..., max_length=100)
    score: Union[int, float] = Field(...)
    accuracy: Any = Field(...)
    duration_seconds: Union[int, float] = Field(...)
    difficulty: str = Field(..., max_length=20)
    xp_earned: Union[int, float] = Field(...)
    reaction_time_ms: Optional[Union[int, float]]=None
    combo_streak: Union[int, float] = Field(...)
    moves_count: Optional[Union[int, float]]=None
    hints_used: Union[int, float] = Field(...)
    level_reached: Optional[Union[int, float]]=None
    is_daily_challenge: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAnalyticsSnapshots(BaseModel):
    user_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    game_category: str = Field(..., max_length=50)
    avg_score: Any = Field(...)
    avg_accuracy: Any = Field(...)
    avg_reaction_time_ms: Optional[Union[int, float]]=None
    avg_problem_solving_speed: Optional[Any]=None
    sessions_count: Union[int, float] = Field(...)
    total_xp_earned: Union[int, float] = Field(...)
    max_combo_streak: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAnalyticsSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    game_category: str = Field(..., max_length=50)
    avg_score: Any = Field(...)
    avg_accuracy: Any = Field(...)
    avg_reaction_time_ms: Optional[Union[int, float]]=None
    avg_problem_solving_speed: Optional[Any]=None
    sessions_count: Union[int, float] = Field(...)
    total_xp_earned: Union[int, float] = Field(...)
    max_combo_streak: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserAchievements(BaseModel):
    user_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_id: Optional[str]=None
    xp_total: Union[int, float] = Field(...)
    current_level: Union[int, float] = Field(...)
    login_streak: Union[int, float] = Field(...)
    last_login_date: Optional[str]=None
    daily_gems: Union[int, float] = Field(...)
    is_guest: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_id: Optional[str]=None
    xp_total: Union[int, float] = Field(...)
    current_level: Union[int, float] = Field(...)
    login_streak: Union[int, float] = Field(...)
    last_login_date: Optional[str]=None
    daily_gems: Union[int, float] = Field(...)
    is_guest: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyChallenges(BaseModel):
    user_id: Union[int, float] = Field(...)
    challenge_date: str = Field(..., max_length=100)
    game_category: str = Field(..., max_length=50)
    game_id: str = Field(..., max_length=100)
    target_score: Union[int, float] = Field(...)
    time_limit_seconds: Optional[Union[int, float]]=None
    difficulty: str = Field(..., max_length=20)
    constraints: Optional[str]=None
    completed: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    gems_awarded: Union[int, float] = Field(...)
    xp_awarded: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyChallengesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    challenge_date: str = Field(..., max_length=100)
    game_category: str = Field(..., max_length=50)
    game_id: str = Field(..., max_length=100)
    target_score: Union[int, float] = Field(...)
    time_limit_seconds: Optional[Union[int, float]]=None
    difficulty: str = Field(..., max_length=20)
    constraints: Optional[str]=None
    completed: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    gems_awarded: Union[int, float] = Field(...)
    xp_awarded: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUserSettings(BaseModel):
    user_id: Union[int, float] = Field(...)
    music_enabled: Union[int, float] = Field(...)
    sfx_enabled: Union[int, float] = Field(...)
    music_volume: Any = Field(...)
    sfx_volume: Any = Field(...)
    selected_music_track: str = Field(..., max_length=50)
    dark_mode: Union[int, float] = Field(...)
    reduced_motion: Union[int, float] = Field(...)
    control_scheme: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    music_enabled: Union[int, float] = Field(...)
    sfx_enabled: Union[int, float] = Field(...)
    music_volume: Any = Field(...)
    sfx_volume: Any = Field(...)
    selected_music_track: str = Field(..., max_length=50)
    dark_mode: Union[int, float] = Field(...)
    reduced_motion: Union[int, float] = Field(...)
    control_scheme: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameDefinitions(BaseModel):
    game_id: str = Field(..., max_length=100)
    category: str = Field(..., max_length=50)
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    icon_emoji: Optional[str]=None
    min_difficulty: str = Field(..., max_length=20)
    max_difficulty: str = Field(..., max_length=20)
    is_active: Union[int, float] = Field(...)
    sort_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameDefinitionsId(BaseModel):
    id: str = Field(..., max_length=100)
    game_id: str = Field(..., max_length=100)
    category: str = Field(..., max_length=50)
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    icon_emoji: Optional[str]=None
    min_difficulty: str = Field(..., max_length=20)
    max_difficulty: str = Field(..., max_length=20)
    is_active: Union[int, float] = Field(...)
    sort_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardEntries(BaseModel):
    user_id: Union[int, float] = Field(...)
    game_category: str = Field(..., max_length=50)
    period: str = Field(..., max_length=20)
    total_score: Union[int, float] = Field(...)
    games_played: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    period_start_date: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    game_category: str = Field(..., max_length=50)
    period: str = Field(..., max_length=20)
    total_score: Union[int, float] = Field(...)
    games_played: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    period_start_date: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameDefinitionsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_definitions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAnalyticsSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_analytics_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAnalyticsSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_analytics_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyChallengesIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyChallengesIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameDefinitionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_definitions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
