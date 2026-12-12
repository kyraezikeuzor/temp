"""Structured errors. Each error has a stable code that agents can act on."""

from __future__ import annotations


class PersonalAIError(Exception):
    code = "error"

    def __init__(self, message: str, **details):
        super().__init__(message)
        self.message = message
        self.details = details

    def to_dict(self) -> dict:
        return {"code": self.code, "message": self.message, "details": self.details}


class ConfigError(PersonalAIError):
    code = "config_error"


class MissingSecret(ConfigError):
    code = "missing_secret"


class ServiceError(PersonalAIError):
    code = "service_error"


class ValidationError(PersonalAIError):
    code = "validation_error"


class Blocked(PersonalAIError):
    """A step that cannot be completed truthfully and reliably.

    reason is one of BLOCK_REASONS.
    """

    code = "blocked"
    BLOCK_REASONS = (
        "missing_fact",
        "assessment",
        "captcha",
        "login_verification",
        "unsupported_step",
        "demographics_not_configured",
        "preflight_failed",
        "resume_not_verified",
        "live_submission_disabled",
        "invalid_statement",
        "unverified_text",
        "writing_check",
        "error",
    )

    def __init__(self, reason: str, message: str, **details):
        if reason not in self.BLOCK_REASONS:
            raise ValueError(f"unknown block reason: {reason}")
        super().__init__(message, **details)
        self.reason = reason

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["reason"] = self.reason
        return data
