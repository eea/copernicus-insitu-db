from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from insitu.passwords import require_password_change


class Command(BaseCommand):
    help = (
        "Makes users change their password at their next login (or next page, "
        "if they are logged in). Changing the password removes the requirement."
    )

    def add_arguments(self, parser):
        parser.add_argument("usernames", nargs="*", help="the users to mark")
        parser.add_argument("--all", action="store_true", help="every active user")

    def handle(self, *args, usernames, all, **options):
        user_model = get_user_model()
        if all == bool(usernames):
            raise CommandError("Give either --all or one or more usernames.")
        if all:
            users = user_model.objects.filter(is_active=True)
        else:
            users = user_model.objects.filter(username__in=usernames)
            missing = set(usernames) - set(users.values_list("username", flat=True))
            if missing:
                raise CommandError(f"Unknown users: {', '.join(sorted(missing))}")
        marked = require_password_change(users)
        self.stdout.write(
            f"{marked} user(s) must change their password "
            f"({users.count() - marked} already had to)."
        )
