import gzip
import json
import re
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from explorer.models import Query

from insitu.tests import base

NUMBERS_SQL = (
    "WITH RECURSIVE numbers(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM numbers WHERE n < 100) "
    'SELECT n AS "Number", \'name \' || n AS "Name", NULL AS "Empty" FROM numbers'
)


class ReportsTest(base.FormCheckTestCase):
    def setUp(self):
        super().setUp()
        self.query = Query.objects.create(title="Numbers", sql=NUMBERS_SQL)
        self.json_url = reverse("reports:json", kwargs={"query_id": self.query.pk})

    def test_reports_list(self):
        self.client.force_login(self.creator)
        resp = self.client.get(reverse("reports:list"))
        self.assertEqual(resp.status_code, 200)

    def test_report_detail_does_not_run_query(self):
        self.client.force_login(self.creator)
        with patch.object(Query, "execute_query_only") as execute_query_only:
            resp = self.client.get(
                reverse("reports:detail", kwargs={"query_id": self.query.pk})
            )
        self.assertEqual(resp.status_code, 200)
        execute_query_only.assert_not_called()

    def test_report_detail_loads_only_local_files(self):
        """The libraries are served from our static files: no CDN script or
        stylesheet the browser would run without an integrity check."""
        self.client.force_login(self.creator)
        resp = self.client.get(
            reverse("reports:detail", kwargs={"query_id": self.query.pk})
        )
        content = resp.content.decode()
        # page tags only (the downloaded HTML file, built in a JS string, may
        # link to a CDN)
        found = re.findall(
            r'^\s*<(?:script|link)[^>]+(?:src|href)="((?:https?:)?//[^"]+)',
            content,
            re.M,
        )
        self.assertEqual(found, [])
        self.assertIn("vendor/codemirror-5.36.0/codemirror.min.js", content)

    def test_report_json_header_and_rows(self):
        self.client.force_login(self.creator)
        resp = self.client.get(self.json_url)
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertEqual(data[0], ["Number", "Name", "Empty"])
        self.assertEqual(len(data), 101)
        self.assertEqual(data[1], ["1", "name 1", "None"])

    def test_report_json_gzip(self):
        self.client.force_login(self.creator)
        resp = self.client.get(self.json_url, HTTP_ACCEPT_ENCODING="gzip")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["Content-Encoding"], "gzip")
        data = json.loads(gzip.decompress(resp.content))
        self.assertEqual(len(data), 101)

    def test_report_json_anonymous_forbidden(self):
        resp = self.client.get(self.json_url)
        self.assertEqual(resp.status_code, 403)

    def test_report_json_anonymous_public_report(self):
        with override_settings(PUBLIC_REPORTS_IDS=[str(self.query.pk)]):
            resp = self.client.get(self.json_url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.content)[0], ["Number", "Name", "Empty"])


class ReportFixtureTest(SimpleTestCase):
    """DJANGO_MIGRATE=yes runs `loaddata explorer` at every start: the fixture
    must hold the same report SQL as docker/update_report_queries.sql, or a
    restart puts back SQL that does not match docker/create_views.sql."""

    def test_fixture_matches_update_script(self):
        root = Path(settings.BASE_DIR)
        fixture = json.loads((root / "insitu/fixtures/explorer.json").read_text())
        queries = {
            o["pk"]: o["fields"] for o in fixture if o["model"] == "explorer.query"
        }
        script = (root / "docker/update_report_queries.sql").read_text()
        updates = re.findall(
            r"UPDATE explorer_query SET sql = \$report\$(.*?)\$report\$\s*"
            r"WHERE id = (\d+) AND title = \$title\$(.*?)\$title\$;",
            script,
            re.S,
        )
        self.assertEqual(len(updates), script.count("UPDATE explorer_query"))
        self.assertTrue(updates)
        for sql, pk, title in updates:
            with self.subTest(report=int(pk)):
                self.assertEqual(queries[int(pk)]["title"], title)
                self.assertEqual(queries[int(pk)]["sql"], sql)


MARKER_SQL = "SELECT 'explorer-marker' AS \"Marker\""


class ExplorerAccessTest(base.FormCheckTestCase):
    """Explorer's own pages run any SQL: staff only. The saved queries are
    used through the reports pages."""

    def setUp(self):
        super().setUp()
        self.staff = base.UserFactory(username="Staff", is_staff=True)

    def test_sql_download_forbidden_for_logged_in_user(self):
        self.client.force_login(self.creator)
        resp = self.client.post("/explorer/download", {"sql": MARKER_SQL})
        self.assertNotIn(b"explorer-marker", resp.content)

    def test_sql_download_forbidden_for_anonymous(self):
        resp = self.client.post("/explorer/download", {"sql": MARKER_SQL})
        self.assertNotIn(b"explorer-marker", resp.content)

    def test_sql_download_allowed_for_staff(self):
        self.client.force_login(self.staff)
        resp = self.client.post("/explorer/download", {"sql": MARKER_SQL})
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"explorer-marker", resp.content)

    def test_saved_query_download_forbidden_for_logged_in_user(self):
        query = Query.objects.create(title="Marker", sql=MARKER_SQL)
        self.client.force_login(self.creator)
        resp = self.client.get(f"/explorer/{query.pk}/download")
        self.assertNotIn(b"explorer-marker", resp.content)

    def test_play_forbidden_for_logged_in_user(self):
        self.client.force_login(self.creator)
        resp = self.client.post("/explorer/play/", {"sql": MARKER_SQL})
        self.assertNotIn(b"explorer-marker", resp.content)


class DownloadReportTest(base.FormCheckTestCase):
    def setUp(self):
        super().setUp()
        self.query = Query.objects.create(title="Marker", sql=MARKER_SQL)
        self.url = reverse("reports:download", kwargs={"query_id": self.query.pk})

    def test_download_logged_in_user(self):
        self.client.force_login(self.creator)
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"explorer-marker", resp.content)

    def test_download_anonymous(self):
        resp = self.client.get(self.url)
        self.assertNotEqual(resp.status_code, 200)
        self.assertNotIn(b"explorer-marker", resp.content)

    def test_download_ignores_params(self):
        query = Query.objects.create(
            title="Param", sql="SELECT '$$name$$' AS \"Value\""
        )
        self.client.force_login(self.creator)
        resp = self.client.get(
            reverse("reports:download", kwargs={"query_id": query.pk}),
            {"params": "name:injected"},
        )
        self.assertNotIn(b"injected", resp.content)
