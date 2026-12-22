import json
import logging

from django import forms
from django.conf import settings
from django.db import models
from django.shortcuts import get_object_or_404
from django.utils.html import mark_safe
from django.utils.translation import gettext_lazy as _

from wagtail.admin.panels import (
    FieldPanel,
    FieldRowPanel,
    InlinePanel,
    MultiFieldPanel,
    PageChooserPanel,
)
from wagtail.fields import StreamField
from wagtail.models import Orderable
from wagtail.search import index

from modelcluster.contrib.taggit import ClusterTaggableManager
from modelcluster.models import ParentalKey, ParentalManyToManyField
from taggit.models import TaggedItemBase

from base.blocks import (
    BaseStreamBlock,
    ContactBlock,
    FAQBlock,
    ImageLinkBlock,
    LinkBlock,
    NavTabBlock,
    NavTabLinksBlock,
    RatingsBlock,
)
from base.choices import Province
from base.forms import PageFeedbackForm, SuggestionForm
from base.models import BasePage
from trips.models import Corridor


logger = logging.getLogger(__name__)


class PartnerPageTag(TaggedItemBase):
    """
    This model allows us to create a many-to-many relationship between the PartnerPage and tags.

    For a longer guide on how to use it refer to
    https://docs.wagtail.org/en/stable/reference/pages/model_recipes.html#tagging

    """

    content_object = ParentalKey("PartnerPage", related_name="tagged_items", on_delete=models.CASCADE)


class PartnerIndexPage(BasePage):
    page_description = "Use this page to show a list of partners"

    intro = models.TextField(help_text="Text to describe the page", blank=True)

    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Landscape mode only; horizontal width between 1000px to 3000px.",
    )

    content_panels = BasePage.content_panels + [
        FieldPanel("intro"),
        FieldPanel("image"),
    ]

    class Meta:
        verbose_name = "partnerindexpage"
        verbose_name_plural = "partnerindexpages"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)

        partners = self.get_children().live().order_by("title")
        context["partners"] = partners

        return context

    def ld_entity(self):

        page_schema = json.dumps(
            {
                "@context": "https://schema.org",
                "@graph": [
                    self._get_breadcrumb_schema(),
                    self._get_image_schema(),
                    self._get_article_schema(),
                    self._get_organisation_schema(),
                    self._get_faq_schema(),
                ],
            },
            ensure_ascii=False,
        )
        return mark_safe(page_schema)

    def _get_breadcrumb_schema(self):

        breadcrumb_schema = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "Argentina",
                    "item": f"{settings.BASE_URI}",
                },
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": "Empresas de Micro",
                    "item": f"{settings.BASE_URI}/empresas-de-bus/",
                },
            ],
        }
        return breadcrumb_schema


class PartnerPage(BasePage):
    """
    A partner page to describe the details of a single partner.
    """

    page_description = "Use this to create a partner detail page"

    logo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    intro = models.TextField(help_text="A brief introduction about the company", blank=True)

    daily_departures = models.PositiveIntegerField(_("Daily departures"), blank=True, null=True)
    countries = models.PositiveIntegerField(_("Countries"), blank=True, null=True)
    cities = models.PositiveIntegerField(_("Cities"), blank=True, null=True)
    num_routes = models.PositiveIntegerField(_("Routes"), blank=True, null=True)

    hero_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    contact = StreamField(
        [("contact", ContactBlock())],
        verbose_name="Contact Information",
        blank=True,
        max_num=1,
        collapsed=True,
    )

    body = StreamField(BaseStreamBlock(), verbose_name="Page body", blank=True, collapsed=True)

    tags = ClusterTaggableManager(through="partners.PartnerPageTag", blank=True)

    amenities = ParentalManyToManyField("partners.Amenity", blank=True)

    destinations = StreamField(
        [("destinations", ImageLinkBlock())],
        verbose_name="Destinations where this operator has presence",
        blank=True,
        max_num=1,
        collapsed=True,
    )

    info = StreamField(
        [("Info", NavTabBlock())],
        verbose_name="Info Section",
        blank=True,
        max_num=1,
        collapsed=True,
    )

    routes = StreamField(
        [("Routes", NavTabLinksBlock())],
        verbose_name="Routes Section",
        blank=True,
        max_num=1,
        collapsed=True,
    )

    faq = StreamField(
        [("faq", FAQBlock())],
        verbose_name="FAQ Section",
        blank=True,
        max_num=1,
        collapsed=True,
    )

    links = StreamField(
        [("Links", LinkBlock())],
        verbose_name="Links Section",
        blank=True,
        max_num=1,
        collapsed=True,
    )

    ratings = StreamField(
        [("Ratings", RatingsBlock())],
        verbose_name="Ratings",
        blank=True,
        max_num=1,
        collapsed=True,
    )

    search_fields = BasePage.search_fields + [
        index.SearchField("body"),
    ]

    content_panels = BasePage.content_panels + [
        FieldPanel("logo", classname="collapsed"),
        FieldPanel("intro", classname="collapsed"),
        FieldRowPanel(
            [
                FieldPanel("countries"),
                FieldPanel("cities"),
                FieldPanel("num_routes"),
                FieldPanel("daily_departures"),
            ],
            heading="Statistics",
            classname="collapsed",
        ),
        MultiFieldPanel(
            [
                FieldPanel("hero_image"),
                InlinePanel("gallery_images", label="Gallery"),
            ],
            heading="Media",
            classname="collapsed",
        ),
        FieldPanel("contact", classname="collapsed"),
        FieldPanel("ratings", classname="collapsed"),
        FieldPanel("info", classname="collapsed"),
        FieldPanel("destinations", classname="collapsed"),
        FieldPanel("body", classname="collapsed"),
        FieldPanel("routes", classname="collapsed"),
        FieldPanel("faq", classname="collapsed"),
        FieldPanel("links", classname="collapsed"),
        MultiFieldPanel(
            [
                FieldPanel("tags"),
                FieldPanel("amenities", widget=forms.CheckboxSelectMultiple),
            ],
            heading="Partner Information",
        ),
    ]
    parent_page_types = ["partners.PartnerIndexPage"]

    class Meta:
        verbose_name = "partnerpage"
        verbose_name_plural = "partnerpages"

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        options = {
            "title": self.title,
            "text": self.intro,
            "url": self.get_full_url(),
        }
        context["options"] = options
        context["gallery_images"] = self.gallery_images.select_related("image")
        context["page_feedback_form"] = self.get_page_feedback_form()
        context["suggestion_form"] = self.get_suggestion_form()
        return context

    def get_page_feedback_form(self):
        # prepopulate the hidden page url field of the form
        initial = {"url": self.url}
        form = PageFeedbackForm(initial=initial)
        return form

    def get_suggestion_form(self):
        initial = {"url": self.url}
        form = SuggestionForm(initial=initial)
        return form

    def get_tags(self):
        """
        Find all the tags that are related to the partner into a list we can access on the template.
        We're additionally adding a URL to access ParterPage objects with that tag
        """

        base_url = self.get_parent().url
        tags = self.tags.all()

        for tag in tags:
            tag.url = f"{base_url}tags/{tag.slug}/"

        return tags

    def ld_entity(self):

        page_schema = json.dumps(
            {
                "@context": "https://schema.org",
                "@graph": [
                    self._get_breadcrumb_schema(),
                    self._get_image_schema(),
                    self._get_article_schema(),
                    self._get_organisation_schema(),
                    self._get_faq_schema(),
                ],
            },
            ensure_ascii=False,
        )
        return mark_safe(page_schema)

    def _get_organisation_schema(self):
        """
        This method is overwritten since operator landing pages should have details about the
        bus operator in the organisation schema markup with aggregated Ratings.
        """

        logo = self.logo or self.listing_image or self.social_image
        logo_url = logo.file.url if logo else ""

        image = self.hero_image or self.listing_image or self.social_image
        image_url = image.file.url if image else ""

        contact = {}
        if self.contact:
            contact.update(self.contact.raw_data[0]["value"])

        email = contact.get("email", settings.DEFAULT_FROM_EMAIL)
        telephone = contact.get("phone", "")
        address = contact.get("address", "")
        website = contact.get("website", self.full_url)

        if self.ratings:
            obj = self.ratings[0].value
            rating_value = str(obj.get_score())
            rating_count = str(obj.get_total_ratings())
        else:
            rating_value = rating_count = 0

        org_schema = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "@id": f"{self.full_url}#organization",
            "name": self.title,
            "url": website,
            "logo": f"{settings.BASE_URI}{logo_url}",
            "image": f"{settings.BASE_URI}{image_url}",
            "description": self.search_description,
            "email": email,
            "telephone": telephone,
            "address": {
                "@type": "PostalAddress",
                "streetAddress": address,
                "addressCountry": "AR",
            },
            "sameAs": [],
            "aggregateRating": {
                "@type": "AggregateRating",
                "ratingValue": rating_value,
                "ratingCount": rating_count,
                "bestRating": "5",
                "worstRating": "1",
            },
        }

        return org_schema

    def _get_breadcrumb_schema(self):

        breadcrumb_schema = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "Argentina",
                    "item": f"{settings.BASE_URI}",
                },
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": "Empresas de micro",
                    "item": self.get_parent().full_url,
                },
                {
                    "@type": "ListItem",
                    "position": 3,
                    "name": self.title,
                    "item": self.full_url,
                },
            ],
        }
        return breadcrumb_schema


class PartnerPageGalleryImage(Orderable):
    page = ParentalKey("PartnerPage", on_delete=models.CASCADE, related_name="gallery_images")
    image = models.ForeignKey("wagtailimages.Image", on_delete=models.CASCADE, related_name="+")
    caption = models.CharField(blank=True, max_length=250)

    panels = ("image", "caption")

    class Meta:
        verbose_name = "partnerpagegallery"
        verbose_name_plural = "partnerpagegallery"


class Amenity(models.Model):
    """
    An Amenity that a partner provides. Generally common across many partners and typically
    represented in a badge with an icon and optional text.
    """

    name = models.CharField(max_length=255)
    icon_name = models.CharField(
        max_length=20,
        help_text="Name of the bootstrap icon",
        blank=True,
        null=True,
    )

    panels = (
        FieldPanel("name"),
        FieldPanel("icon_name"),
    )

    class Meta:
        verbose_name = "Amenity"
        verbose_name_plural = "Amenities"

    def __str__(self):
        return self.name


class ScheduleIndexPage(BasePage):
    page_description = "Use this page to show a list of all schedules"
    intro = models.TextField(help_text="Text to describe the page", blank=True)
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Landscape mode only; horizontal width between 1000px and 3000px.",
    )
    body = StreamField(BaseStreamBlock(search_index=False), verbose_name="Page body", blank=True, collapsed=True)
    faq = StreamField(
        [("faq", FAQBlock(search_index=False))],
        verbose_name="FAQ Section",
        blank=True,
        max_num=1,
        collapsed=True,
    )
    content_panels = BasePage.content_panels + [
        FieldPanel("intro", classname="collapsed"),
        FieldPanel("image", classname="collapsed"),
        FieldPanel("body", classname="collapsed"),
        FieldPanel("faq", classname="collapsed"),
    ]

    class Meta:
        verbose_name = "Schedule Index Page"
        verbose_name_plural = "Schedule Index Pages"

    def children(self):
        return self.get_children().specific().live()

    def ld_entity(self):
        page_schema = json.dumps(
            {
                "@context": "https://schema.org",
                "@graph": [
                    self._get_breadcrumb_schema(),
                    self._get_image_schema(),
                    self._get_faq_schema(),
                    self._get_article_schema(),
                    self._get_organisation_schema(),
                ],
            },
            ensure_ascii=False,
        )
        return mark_safe(page_schema)

    def _get_breadcrumb_schema(self):
        breadcrumb_schema = {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "Inicio",
                    "item": f"{settings.BASE_URI}",
                },
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": "Horarios",
                    "item": self.full_url,
                },
            ],
        }

        return breadcrumb_schema


class SchedulePage(BasePage):
    page_description = "Use this to show a timetable of departures"

    code = models.CharField(_("corridor code"), max_length=20, blank=True)
    intro = models.TextField(help_text="Text to describe the page", blank=True)
    logo = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    return_page = models.ForeignKey(
        "wagtailcore.Page",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    province = models.CharField(_("Province"), max_length=20, choices=Province, blank=True)
    contact = StreamField(
        [("Contact", ContactBlock(search_index=False))],
        verbose_name="Contact Information",
        blank=True,
        max_num=1,
        collapsed=True,
    )
    body = StreamField(BaseStreamBlock(search_index=False), verbose_name="Page body", blank=True, collapsed=True)
    terminals = StreamField(
        [("Terminals", LinkBlock(search_index=False))],
        verbose_name="Terminals Section",
        blank=True,
        max_num=1,
        collapsed=True,
    )
    companies = StreamField(
        [("Companies", LinkBlock(search_index=False))],
        verbose_name="Companies Section",
        blank=True,
        max_num=1,
        collapsed=True,
    )
    routes = StreamField(
        [("Routes", NavTabLinksBlock(search_index=False))],
        verbose_name="Outbound Inbound routes",
        blank=True,
        max_num=1,
        collapsed=True,
    )
    faq = StreamField(
        [("faq", FAQBlock(search_index=False))],
        blank=True,
        max_num=1,
        collapsed=True,
    )

    content_panels = BasePage.content_panels + [
        FieldRowPanel(
            [
                FieldPanel("code"),
                FieldPanel("province"),
                PageChooserPanel("return_page"),
            ],
            classname="collapsed",
        ),
        FieldPanel("logo", classname="collapsed"),
        FieldPanel("contact", classname="collapsed"),
        FieldPanel("intro", classname="collapsed"),
        FieldPanel("body", classname="collapsed"),
        FieldPanel("companies", classname="collapsed"),
        FieldPanel("terminals", classname="collapsed"),
        FieldPanel("routes", classname="collapsed"),
        FieldPanel("faq", classname="collapsed"),
    ]

    class Meta:
        verbose_name = "Schedule Page"
        verbose_name_plural = "Schedule Pages"

    def __str__(self) -> str:
        return self.title

    def get_context(self, request, *args, **kwargs) -> dict:
        ctx = super().get_context(request, *args, **kwargs)
        corridor = get_object_or_404(Corridor, code=self.code)
        schedule = Corridor.objects.get_departure_by_days(obj=corridor)
        ctx["corridor"] = corridor
        ctx["schedule"] = schedule
        return ctx
