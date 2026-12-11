# Copyright 2026 Domatix <https://www.domatix.cloud>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import timedelta
from unittest.mock import patch

from odoo import fields
from odoo.tests import tagged

from odoo.addons.social_media_base.tests.test_social_common import (
    TestSocialMediaBaseCommon,
)


@tagged("post_install", "-at_install")
class TestStatisticsDashboard(TestSocialMediaBaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Statistics = cls.env["social.account.statistics"]
        cls.account = cls.social_account_id
        cls.account.post_account_ids.unlink()

    def _series_row(self, day, **values):
        return self.Statistics.create(
            dict({"account_id": self.account.id, "date": day}, **values)
        )

    def _publication(self, **values):
        return self.env["social.post.account"].create(
            dict(
                {
                    "post_id": self.social_post_id.id,
                    "account_id": self.account.id,
                    "message": "Imported",
                },
                **values,
            )
        )

    def test_the_screen_data_comes_from_the_rows_of_the_period(self):
        today = fields.Date.context_today(self.Statistics)
        self._series_row(today, impression_count=100, like_count=10, engagement=0.1)
        self._series_row(
            today - timedelta(days=1),
            impression_count=50,
            like_count=5,
            engagement=0.1,
        )
        self._publication(
            state="posted",
            published_date=fields.Datetime.now(),
            impression_count=30,
            like_count=3,
            post_account_url="https://example.com/post",
        )
        data = self.Statistics.get_dashboard_data(7)
        self.assertEqual(data["period"], 7)
        self.assertEqual(len(data["series"]), 7)
        self.assertEqual(data["series"][-1]["date"], fields.Date.to_string(today))
        self.assertEqual(data["series"][-1]["impressions"], 100)
        self.assertEqual(data["series"][-1]["engagement"], 10.0)
        self.assertEqual(data["kpis"]["impressions"], 150)
        self.assertEqual(data["kpis"]["engagement"], 10.0)
        row = next(item for item in data["by_account"] if item["id"] == self.account.id)
        self.assertEqual(row["impressions"], 150)
        self.assertEqual(row["engagement"], 10.0)
        self.assertEqual(row["name"], self.account.name)
        self.assertEqual(len(data["top_posts"]), 1)
        self.assertEqual(data["top_posts"][0]["message"], "Imported")
        self.assertFalse(data["top_posts"][0]["image_url"])

    def test_the_screen_data_can_be_narrowed_to_one_account(self):
        today = fields.Date.context_today(self.Statistics)
        other = self.SocialAccount.create(
            {"name": "Another", "media_id": self.social_media_id.id}
        )
        self._series_row(today, impression_count=10)
        self.Statistics.create(
            {"account_id": other.id, "date": today, "impression_count": 90}
        )
        data = self.Statistics.get_dashboard_data(7, self.account.id)
        self.assertEqual([item["id"] for item in data["by_account"]], [self.account.id])
        self.assertEqual(data["kpis"]["impressions"], 10)

    def test_top_posts_with_broken_image_urls_are_kept(self):
        self.social_post_account_id.write(
            {
                "state": "posted",
                "published_date": fields.Datetime.now(),
                "impression_count": 10,
            }
        )
        with patch(
            "odoo.addons.social_media_base_statistics.models."
            "social_account_statistics.json.loads",
            side_effect=ValueError("bad json"),
        ):
            data = self.Statistics.get_dashboard_data()
        self.assertTrue(all(post["image_url"] is False for post in data["top_posts"]))

    def test_engagement_percent_is_averaged_by_the_pivot(self):
        self.assertEqual(
            self.Statistics._fields["engagement_percent"].aggregator, "avg"
        )
