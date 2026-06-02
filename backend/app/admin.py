"""SQLAdmin database administrative panel configuration."""

import logging

from fastapi import FastAPI
from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request

from app.core.config import settings
from app.core.exceptions import AuthenticationError
from app.db.models.chat_file import ChatFile
from app.db.models.conversation import Conversation, Message, ToolCall
from app.db.models.message_rating import MessageRating

# Import DB Models
from app.db.models.user import User
from app.db.models.user_slash_command import UserSlashCommand
from app.db.session import engine, get_db_context
from app.services.user import UserService

logger = logging.getLogger(__name__)


class AdminAuth(AuthenticationBackend):
    """Authentication backend for the SQLAdmin panel."""

    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = form.get("username")
        password = form.get("password")

        if not username or not password:
            return False

        async with get_db_context() as db:
            user_service = UserService(db)
            try:
                user = await user_service.authenticate(email=str(username), password=str(password))
                if user.role == "admin" or getattr(user, "is_app_admin", False):
                    request.session.update({
                        "token": "authenticated",
                        "user_id": str(user.id),
                        "user_email": user.email,
                    })
                    logger.info(f"Admin user logged in to SQLAdmin: {user.email}")
                    return True
                else:
                    logger.warning(f"Non-admin user attempt to access SQLAdmin: {user.email}")
            except AuthenticationError as e:
                logger.warning(f"Failed login attempt for SQLAdmin: {username}. Error: {e}")
            except Exception as e:
                logger.error(f"Error during SQLAdmin authentication: {e}", exc_info=True)

        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        token = request.session.get("token")
        return bool(token)


class UserAdminView(ModelView, model=User):
    column_list = [
        User.id,
        User.email,
        User.full_name,
        User.role,
        User.is_active,
        User.is_app_admin,
        User.created_at,
    ]
    column_searchable_list = [User.email, User.full_name]
    column_sortable_list = [User.created_at, User.email]
    column_details_exclude_list = [User.hashed_password]
    form_excluded_columns = [User.hashed_password]
    can_create = True
    can_edit = True
    can_delete = True
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-user"


class ConversationAdminView(ModelView, model=Conversation):
    column_list = [
        Conversation.id,
        Conversation.user_id,
        Conversation.title,
        Conversation.is_archived,
        Conversation.created_at,
    ]
    column_searchable_list = [Conversation.title]
    column_sortable_list = [Conversation.created_at]
    column_details_list = "__all__"
    can_create = False
    can_edit = True
    can_delete = True
    name = "Conversation"
    name_plural = "Conversations"
    icon = "fa-solid fa-comments"


class MessageAdminView(ModelView, model=Message):
    column_list = [
        Message.id,
        Message.conversation_id,
        Message.role,
        Message.model_name,
        Message.tokens_used,
        Message.created_at,
    ]
    column_searchable_list = [Message.content]
    column_sortable_list = [Message.created_at]
    column_details_list = "__all__"
    can_create = False
    can_edit = True
    can_delete = True
    name = "Message"
    name_plural = "Messages"
    icon = "fa-solid fa-comment"


class ToolCallAdminView(ModelView, model=ToolCall):
    column_list = [
        ToolCall.id,
        ToolCall.message_id,
        ToolCall.tool_name,
        ToolCall.status,
        ToolCall.started_at,
        ToolCall.duration_ms,
    ]
    column_searchable_list = [ToolCall.tool_name]
    column_sortable_list = [ToolCall.started_at, ToolCall.duration_ms]
    column_details_list = "__all__"
    can_create = False
    can_edit = False
    can_delete = True
    name = "Tool Call"
    name_plural = "Tool Calls"
    icon = "fa-solid fa-wrench"


class ChatFileAdminView(ModelView, model=ChatFile):
    column_list = [
        ChatFile.id,
        ChatFile.user_id,
        ChatFile.filename,
        ChatFile.mime_type,
        ChatFile.size,
        ChatFile.file_type,
        ChatFile.created_at,
    ]
    column_searchable_list = [ChatFile.filename]
    column_sortable_list = [ChatFile.created_at, ChatFile.size]
    column_details_list = "__all__"
    can_create = False
    can_edit = False
    can_delete = True
    name = "Chat File"
    name_plural = "Chat Files"
    icon = "fa-solid fa-file"


class MessageRatingAdminView(ModelView, model=MessageRating):
    column_list = [
        MessageRating.id,
        MessageRating.message_id,
        MessageRating.user_id,
        MessageRating.rating,
        MessageRating.comment,
        MessageRating.created_at,
    ]
    column_searchable_list = [MessageRating.comment]
    column_sortable_list = [MessageRating.created_at, MessageRating.rating]
    column_details_list = "__all__"
    can_create = False
    can_edit = True
    can_delete = True
    name = "Message Rating"
    name_plural = "Message Ratings"
    icon = "fa-solid fa-star"


class UserSlashCommandAdminView(ModelView, model=UserSlashCommand):
    column_list = [
        UserSlashCommand.id,
        UserSlashCommand.user_id,
        UserSlashCommand.name,
        UserSlashCommand.is_enabled,
        UserSlashCommand.created_at,
    ]
    column_searchable_list = [UserSlashCommand.name, UserSlashCommand.prompt]
    column_sortable_list = [UserSlashCommand.created_at]
    column_details_list = "__all__"
    can_create = True
    can_edit = True
    can_delete = True
    name = "Slash Command Override"
    name_plural = "Slash Command Overrides"
    icon = "fa-solid fa-terminal"


def setup_admin(app: FastAPI) -> Admin:
    """Initialize and register SQLAdmin with the FastAPI application."""
    authentication_backend = AdminAuth(secret_key=settings.SECRET_KEY)
    admin = Admin(
        app=app,
        engine=engine,
        authentication_backend=authentication_backend,
        base_url="/admin",
        title="Admin Panel",
    )

    # Register views
    admin.add_view(UserAdminView)
    admin.add_view(ConversationAdminView)
    admin.add_view(MessageAdminView)
    admin.add_view(ToolCallAdminView)
    admin.add_view(ChatFileAdminView)
    admin.add_view(MessageRatingAdminView)
    admin.add_view(UserSlashCommandAdminView)

    return admin
