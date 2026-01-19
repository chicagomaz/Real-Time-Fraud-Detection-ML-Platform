from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class FeatureType(Enum):
    NUMERICAL = "numerical"
    CATEGORICAL = "categorical"
    BOOLEAN = "boolean"
    TIMESTAMP = "timestamp"


class EntityType(Enum):
    USER = "user"
    MERCHANT = "merchant"
    TRANSACTION = "transaction"


@dataclass
class FeatureDefinition:
    name: str
    feature_type: FeatureType
    entity_type: EntityType
    description: str
    computation_logic: str
    dependencies: List[str] = field(default_factory=list)
    sla_seconds: int = 300
    version: str = "v1"
    owner: str = "data-engineering"
    is_active: bool = True


# User Features
USER_FEATURES = [
    FeatureDefinition(
        name="user_avg_amount",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.USER,
        description="Average transaction amount for user over 30 days",
        computation_logic="AVG(amount) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
    FeatureDefinition(
        name="user_stddev_amount",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.USER,
        description="Standard deviation of transaction amounts",
        computation_logic="STDDEV(amount) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
    FeatureDefinition(
        name="user_total_transactions",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.USER,
        description="Total transaction count over 30 days",
        computation_logic="COUNT(*) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
    FeatureDefinition(
        name="user_category_diversity",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.USER,
        description="Number of unique merchant categories",
        computation_logic="COUNT(DISTINCT merchant_category) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
    FeatureDefinition(
        name="user_avg_distance",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.USER,
        description="Average distance from home for transactions",
        computation_logic="AVG(distance_from_home) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
    FeatureDefinition(
        name="user_weekend_transactions",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.USER,
        description="Count of weekend transactions",
        computation_logic="COUNTIF(is_weekend) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
    FeatureDefinition(
        name="user_night_transactions",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.USER,
        description="Count of nighttime transactions (10pm-6am)",
        computation_logic="COUNTIF(hour BETWEEN 22 AND 6) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
]

# Merchant Features
MERCHANT_FEATURES = [
    FeatureDefinition(
        name="merchant_fraud_rate",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.MERCHANT,
        description="Historical fraud rate for merchant",
        computation_logic="COUNTIF(is_fraud) / COUNT(*) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
    FeatureDefinition(
        name="merchant_transaction_count",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.MERCHANT,
        description="Total transactions processed by merchant",
        computation_logic="COUNT(*) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
    FeatureDefinition(
        name="merchant_amount_stddev",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.MERCHANT,
        description="Standard deviation of transaction amounts at merchant",
        computation_logic="STDDEV(amount) OVER 30d window",
        dependencies=["silver_transactions"],
    ),
]

# Transaction Features (real-time)
TRANSACTION_FEATURES = [
    FeatureDefinition(
        name="transactions_last_hour",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.TRANSACTION,
        description="Number of transactions by user in last hour",
        computation_logic="COUNT(*) WHERE timestamp > NOW() - 1h",
        dependencies=["streaming_transactions"],
        sla_seconds=5,
    ),
    FeatureDefinition(
        name="transactions_last_day",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.TRANSACTION,
        description="Number of transactions by user in last 24 hours",
        computation_logic="COUNT(*) WHERE timestamp > NOW() - 24h",
        dependencies=["streaming_transactions"],
        sla_seconds=5,
    ),
    FeatureDefinition(
        name="time_since_last",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.TRANSACTION,
        description="Seconds since user's last transaction",
        computation_logic="NOW() - MAX(prev_timestamp)",
        dependencies=["streaming_transactions"],
        sla_seconds=5,
    ),
    FeatureDefinition(
        name="amount_change_ratio",
        feature_type=FeatureType.NUMERICAL,
        entity_type=EntityType.TRANSACTION,
        description="Ratio of current amount to previous amount",
        computation_logic="(amount - prev_amount) / prev_amount",
        dependencies=["streaming_transactions"],
        sla_seconds=5,
    ),
]

ALL_FEATURES = USER_FEATURES + MERCHANT_FEATURES + TRANSACTION_FEATURES


def get_feature_by_name(name: str) -> Optional[FeatureDefinition]:
    """Look up a feature definition by name"""
    for feature in ALL_FEATURES:
        if feature.name == name:
            return feature
    return None


def get_features_by_entity(entity_type: EntityType) -> List[FeatureDefinition]:
    """Get all features for a given entity type"""
    return [f for f in ALL_FEATURES if f.entity_type == entity_type]
