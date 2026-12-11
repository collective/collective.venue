Fix a ValueError in the iCalendar export of events whose venue has no coordinates: such events get no GEO property now, instead of failing the whole export.
@jensens
