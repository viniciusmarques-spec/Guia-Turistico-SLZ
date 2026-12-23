from app.extensions import db
from app.models import Notification, User


def notify_user(user_id: int, title: str, message: str, link: str = "", commit: bool = False) -> Notification:
    """Cria uma notificação para um usuário específico."""
    notif = Notification(user_id=user_id, title=title, message=message, link=link)
    db.session.add(notif)
    if commit:
        db.session.commit()
    return notif


def notify_all_users(title: str, message: str, link: str = "", commit: bool = False) -> int:
    """Envia uma notificação em lote para todos os usuários ativos (ex: novos locais/eventos)."""
    users = User.query.filter_by(active=True).all()
    for user in users:
        db.session.add(Notification(user_id=user.id, title=title, message=message, link=link))
    if commit:
        db.session.commit()
    return len(users)
