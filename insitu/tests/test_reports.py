import gzip
import json
from unittest.mock import patch

from django.test import override_settings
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
