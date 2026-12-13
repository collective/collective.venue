from collective.venue import utils
from collective.venue.behaviors import ILocation
from collective.venue.behaviors import IOrganizer
from plone.app.dexterity.behaviors.metadata import IBasic
from plone.app.event.ical.exporter import ICalendarEventComponent
from plone.app.uuid.utils import uuidToObject
from plone.event.interfaces import IICalendarEventComponent
from zope.interface import implementer


try:
    from collective.geolocationbehavior.geolocation import IGeolocatable
except ImportError:
    IGeolocatable = None


@implementer(IICalendarEventComponent)
class VenueICalendarEventComponent(ICalendarEventComponent):
    """Returns an icalendar object of the event."""

    @property
    def location(self):
        if not ILocation.providedBy(self.context):
            return super().location

        ref = ILocation(self.context)
        item = uuidToObject(ref.location_uid)

        ret = None
        if item:
            basic = IBasic(item, None)
            locationstring = utils.join_nonempty(
                [basic.title, utils.get_venue_address_string(item)], sep=", "
            )
            ret = {
                "value": locationstring,
                "parameters": {"altrep": item.absolute_url()},
            }
        else:
            ret = {"value": ref.location_notes}

        return ret

    @property
    def contact(self):
        if not IOrganizer.providedBy(self.context):
            return super().contact

        ref = IOrganizer(self.context)
        item = uuidToObject(ref.organizer_uid)

        ret = None
        if item:
            basic = IBasic(item, None)
            retstring = utils.join_nonempty(
                [basic.title, utils.get_venue_contact_string(item)], sep=", "
            )
            ret = {"value": retstring}
        else:
            ret = {"value": ref.organizer_notes}

        return ret

    @property
    def geo(self):
        if not ILocation.providedBy(self.context):
            return super().geo

        ref = ILocation(self.context)
        item = uuidToObject(ref.location_uid)

        if IGeolocatable is None or not IGeolocatable.providedBy(item):
            return super().geo

        geolocation = getattr(IGeolocatable(item, None), "geolocation", None)
        latitude = getattr(geolocation, "latitude", None)
        longitude = getattr(geolocation, "longitude", None)
        if latitude is None or longitude is None:
            # A venue without coordinates: icalendar only takes two floats.
            return super().geo

        return {"value": (latitude, longitude)}
