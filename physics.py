"""
Physics module for circular motion calculations.

This module provides functions to calculate centripetal acceleration,
period from angular velocity, and angular velocity from RPM.
"""

import math


def centripetal_acceleration(r: float, v: float = None, omega: float = None) -> float:
    """
    Calculate centripetal acceleration.

    Centripetal acceleration can be calculated using either linear velocity
    or angular velocity:
    - a_c = v² / r  (using linear velocity)
    - a_c = ω² * r  (using angular velocity)

    Args:
        r: Radius of the circular path (in meters).
        v: Linear velocity (in m/s). Either v or omega must be provided.
        omega: Angular velocity (in rad/s). Either v or omega must be provided.

    Returns:
        Centripetal acceleration (in m/s²).

    Raises:
        ValueError: If neither v nor omega is provided, or if both are provided.
        ValueError: If radius is not positive.

    Examples:
        >>> centripetal_acceleration(r=10, v=5)
        2.5
        >>> centripetal_acceleration(r=10, omega=0.5)
        2.5
    """
    if r <= 0:
        raise ValueError("Radius must be positive")

    if v is not None and omega is not None:
        raise ValueError("Provide either v or omega, not both")

    if v is not None:
        # a_c = v² / r
        return (v ** 2) / r
    elif omega is not None:
        # a_c = ω² * r
        return (omega ** 2) * r
    else:
        raise ValueError("Either v or omega must be provided")


def period_from_angular_velocity(omega: float) -> float:
    """
    Calculate the period from angular velocity.

    Formula: T = 2π / ω

    Args:
        omega: Angular velocity (in rad/s).

    Returns:
        Period (in seconds).

    Raises:
        ValueError: If omega is zero or negative.

    Examples:
        >>> period_from_angular_velocity(math.pi)
        2.0
        >>> period_from_angular_velocity(2 * math.pi)
        1.0
    """
    if omega <= 0:
        raise ValueError("Angular velocity must be positive")

    return (2 * math.pi) / omega


def angular_velocity_from_rpm(rpm: float) -> float:
    """
    Calculate angular velocity from revolutions per minute (RPM).

    Formula: ω = RPM * 2π / 60

    Args:
        rpm: Revolutions per minute.

    Returns:
        Angular velocity (in rad/s).

    Raises:
        ValueError: If rpm is negative.

    Examples:
        >>> angular_velocity_from_rpm(60)
        6.283185307179586
        >>> angular_velocity_from_rpm(1)
        0.10471975511965977
    """
    if rpm < 0:
        raise ValueError("RPM cannot be negative")

    return (rpm * 2 * math.pi) / 60
