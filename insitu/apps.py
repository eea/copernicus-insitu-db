# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.apps import AppConfig


class InsituConfig(AppConfig):
    name = "insitu"

    def ready(self):
        # the receiver that clears a forced password change
        from insitu import passwords  # noqa: F401

    class Meta:
        app_label = "insitu"
