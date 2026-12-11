# Copyright 2026 Domatix <https://www.domatix.cloud>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Social Media Base Statistics",
    "summary": "Dashboard of the figures the social media report for the accounts",
    "version": "19.0.1.0.0",
    "category": "Social Network",
    "development_status": "Beta",
    "license": "AGPL-3",
    "author": "Domatix, Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/social",
    "depends": ["social_media_base"],
    "data": [
        "views/social_account_statistics_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "social_media_base_statistics/static/src/xml/**/*.xml",
            "social_media_base_statistics/static/src/scss/**/*.scss",
            "social_media_base_statistics/static/src/js/**/*.js",
        ],
    },
    "installable": True,
}
