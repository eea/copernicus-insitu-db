"""The JSON of the list pages (insitu/views/listing.py): filters across
tables, soft-deleted links, the filter options, search, sorting, cells."""

from django.urls import reverse

from insitu.tests import base

ID, NAME = 0, 1


class ListTestCase(base.FormCheckTestCase):
    url = None

    def setUp(self):
        super().setUp()
        self.metrics = base.RequirementFactory.create_metrics(self.creator)

    def get(self, **params):
        resp = self.client.get(reverse(self.url), params)
        self.assertEqual(resp.status_code, 200)
        return resp.json()

    def ids(self, **params):
        return sorted(row[ID] for row in self.get(**params)["data"])

    def options(self, name, **params):
        return self.get(**params)["filters"][name]["options"]

    def requirement(self, **kwargs):
        return base.RequirementFactory(
            created_by=self.creator, **self.metrics, **kwargs
        )

    def data(self, **kwargs):
        return base.DataFactory(created_by=self.creator, **kwargs)

    def link(self, data, requirement, component=None, product=None):
        """data -> requirement -> product (of `component`); returns the links."""
        product = product or base.ProductFactory(
            component=component or base.ComponentFactory()
        )
        product_requirement = base.ProductRequirementFactory(
            created_by=self.creator, product=product, requirement=requirement
        )
        data_requirement = base.DataRequirementFactory(
            created_by=self.creator, data=data, requirement=requirement
        )
        return data_requirement, product_requirement


class DataListTest(ListTestCase):
    url = "data:json"

    def test_component_through_live_links_only(self):
        atmosphere = base.ComponentFactory(name="Atmosphere")
        kept = self.data(name="kept")
        self.link(kept, self.requirement(), atmosphere)

        # the data-requirement link was removed
        removed_link = self.data(name="removed link")
        data_requirement, _ = self.link(removed_link, self.requirement(), atmosphere)
        data_requirement.delete()

        # the product-requirement link was removed
        removed_product_link = self.data(name="removed product link")
        _, product_requirement = self.link(
            removed_product_link, self.requirement(), atmosphere
        )
        product_requirement.delete()

        # the requirement was removed
        removed_requirement = self.data(name="removed requirement")
        requirement = self.requirement()
        self.link(removed_requirement, requirement, atmosphere)
        requirement.delete()

        self.assertEqual(self.ids(component="Atmosphere"), [kept.pk])

    def test_record_linked_twice_is_listed_once(self):
        atmosphere = base.ComponentFactory(name="Atmosphere")
        data = self.data()
        self.link(data, self.requirement(), atmosphere)
        self.link(data, self.requirement(), atmosphere)
        resp = self.get(component="Atmosphere")
        self.assertEqual(resp["recordsFiltered"], 1)
        self.assertEqual([row[ID] for row in resp["data"]], [data.pk])

    def test_requirement_filter(self):
        data = self.data()
        self.link(data, self.requirement(name="Wind"))
        other = self.data()
        data_requirement, _ = self.link(other, self.requirement(name="Wind"))
        data_requirement.delete()
        self.assertEqual(self.ids(requirement="Wind"), [data.pk])

    def test_filters_combine(self):
        ocean = base.ComponentFactory(name="Ocean")
        area = base.AreaFactory(name="Global")
        both = self.data(area=area)
        self.link(both, self.requirement(), ocean)
        self.link(self.data(), self.requirement(), ocean)
        self.assertEqual(self.ids(component="Ocean", area="Global"), [both.pk])

    def test_options_follow_the_results(self):
        ocean = base.ComponentFactory(name="Ocean")
        land = base.ComponentFactory(name="Land")
        area = base.AreaFactory(name="Global")
        data = self.data(area=area)
        self.link(data, self.requirement(name="Waves"), ocean)
        other = self.data()
        self.link(other, self.requirement(name="Soil"), land)
        removed = self.data()
        data_requirement, _ = self.link(removed, self.requirement(name="Gone"), land)
        data_requirement.delete()

        # removed links bring no options
        self.assertEqual(self.options("component"), ["Land", "Ocean"])
        self.assertEqual(self.options("requirement"), ["Soil", "Waves"])
        # options of the filtered records only
        self.assertEqual(self.options("requirement", area="Global"), ["Waves"])
        self.assertEqual(self.options("component", area="Global"), ["Ocean"])
        self.assertEqual(
            self.get(area="Global")["filters"]["area"]["selected"], "Global"
        )

    def test_boolean_filter(self):
        yes = self.data(copernicus_service_product=True)
        no = self.data(copernicus_service_product=False)
        self.assertEqual(self.ids(copernicus_service_product="true"), [yes.pk])
        self.assertEqual(self.ids(copernicus_service_product="false"), [no.pk])
        self.assertEqual(self.ids(copernicus_service_product="maybe"), [])
        self.assertEqual(self.options("copernicus_service_product"), [False, True])

    def test_all_means_no_filter(self):
        data = self.data()
        self.assertEqual(self.ids(component="All", area="All"), [data.pk])

    def test_cells(self):
        data = self.data(name="Sea <level>")
        row = self.get()["data"][0]
        url = reverse("data:detail", kwargs={"pk": data.pk})
        self.assertEqual(row[NAME], '<a href="{}">Sea &lt;level&gt;</a>'.format(url))
        self.assertEqual(
            row[2:10],
            [
                data.update_frequency.name,
                data.area.name,
                data.timeliness.name,
                data.data_policy.name,
                data.data_type.name,
                data.data_format.name,
                data.quality_control_procedure.name,
                data.dissemination.name,
            ],
        )
        self.assertEqual(row[10:], ["draft", data.status.name])

    def test_empty_picklist_is_empty_cell_and_sorted_last(self):
        empty = self.data(area=None)
        full = self.data(area=base.AreaFactory(name="Global"))
        for direction in ("asc", "desc"):
            resp = self.get(**{"order[0][column]": 3, "order[0][dir]": direction})
            self.assertEqual([row[ID] for row in resp["data"]], [full.pk, empty.pk])
        self.assertEqual(resp["data"][1][3], "")


class RequirementListTest(ListTestCase):
    url = "requirement:json"

    def product_link(self, requirement, product):
        return base.ProductRequirementFactory(
            created_by=self.creator, product=product, requirement=requirement
        )

    def test_product_and_component(self):
        product = base.ProductFactory(
            name="Waves", component=base.ComponentFactory(name="Ocean")
        )
        kept = self.requirement()
        self.product_link(kept, product)
        removed_link = self.requirement()
        self.product_link(removed_link, product).delete()

        deleted_product = base.ProductFactory(
            name="Waves", component=base.ComponentFactory(name="Ocean")
        )
        self.product_link(self.requirement(), deleted_product)
        deleted_product._deleted = True
        deleted_product.save()

        self.assertEqual(self.ids(product="Waves"), [kept.pk])
        self.assertEqual(self.ids(component="Ocean"), [kept.pk])
        self.assertEqual(self.options("product"), ["Waves"])

    def test_cells(self):
        requirement = self.requirement(name="Wind")
        row = self.get()["data"][0]
        url = reverse("requirement:detail", kwargs={"pk": requirement.pk})
        self.assertEqual(row[NAME], '<a href="{}">Wind</a>'.format(url))
        self.assertEqual(row[8], "T: 40 - B: 20 - G: 10")  # scale
        self.assertEqual(
            row[13],
            ", ".join(str(ev) for ev in requirement.essential_variables.all()),
        )

    def test_sort_by_essential_variables(self):
        first = self.requirement(name="first")
        second = self.requirement(name="second")
        first.essential_variables.set(
            [
                base.EssentialVariableFactory(domain="A"),
                base.EssentialVariableFactory(domain="Z"),
            ]
        )
        second.essential_variables.set([base.EssentialVariableFactory(domain="M")])
        order = {"order[0][column]": 13}
        # going up by the smallest value, going down by the largest
        self.assertEqual(
            [r[ID] for r in self.get(**order, **{"order[0][dir]": "asc"})["data"]],
            [first.pk, second.pk],
        )
        self.assertEqual(
            [r[ID] for r in self.get(**order, **{"order[0][dir]": "desc"})["data"]],
            [first.pk, second.pk],
        )


class ProductListTest(ListTestCase):
    url = "product:json"

    def test_search(self):
        wind = base.ProductFactory(name="Wind speed", acronym="WSP")
        base.ProductFactory(name="Sea level", acronym="SLV")
        self.assertEqual(self.ids(**{"search[value]": "speed"}), [wind.pk])
        self.assertEqual(self.ids(**{"search[value]": "SPEED"}), [wind.pk])
        # acronyms: contains too
        self.assertEqual(self.ids(**{"search[value]": "ws"}), [wind.pk])
        # the id: exact
        self.assertEqual(self.ids(**{"search[value]": str(wind.pk)}), [wind.pk])

    def test_sort_by_name_ignores_case(self):
        b = base.ProductFactory(name="b")
        a = base.ProductFactory(name="A")
        c = base.ProductFactory(name="C")
        resp = self.get(**{"order[0][column]": NAME, "order[0][dir]": "asc"})
        self.assertEqual([r[ID] for r in resp["data"]], [a.pk, b.pk, c.pk])

    def test_entities(self):
        component = base.ComponentFactory(name="Ocean")
        component.entrusted_entities.set(
            [
                base.EntrustedEntityFactory(acronym="ECMWF"),
                base.EntrustedEntityFactory(acronym="MOI"),
            ]
        )
        product = base.ProductFactory(component=component)
        base.ProductFactory()
        self.assertEqual(self.ids(entity="MOI"), [product.pk])
        row = self.get(entity="MOI")["data"][0]
        self.assertEqual(row[3], "ECMWF, MOI")

    def test_paging_and_show_all(self):
        for i in range(12):
            base.ProductFactory(name="p{:02}".format(i))
        resp = self.get(start=10, length=10)
        self.assertEqual(resp["recordsTotal"], 12)
        self.assertEqual(len(resp["data"]), 2)
        self.assertEqual(len(self.get(length=-1)["data"]), 12)

    def test_query_count_does_not_grow_with_rows(self):
        for _ in range(3):
            base.ProductFactory()
        with self.assertNumQueries(10):
            self.get(length=-1)
        for _ in range(10):
            base.ProductFactory()
        with self.assertNumQueries(10):
            self.get(length=-1)


class DataProviderListTest(ListTestCase):
    url = "provider:json"

    def provider_with_data(self, component, **kwargs):
        provider = base.DataProviderFactory(created_by=self.creator, **kwargs)
        data = self.data()
        relation = base.DataProviderRelationFactory(
            created_by=self.creator, data=data, provider=provider
        )
        self.link(data, self.requirement(), component)
        return provider, relation

    def test_component_through_live_links_only(self):
        ocean = base.ComponentFactory(name="Ocean")
        kept, _ = self.provider_with_data(ocean)
        removed, relation = self.provider_with_data(ocean)
        relation.delete()
        self.assertEqual(self.ids(component="Ocean"), [kept.pk])
        self.assertEqual(self.options("component"), ["Ocean"])

    def test_country_options_follow_the_results(self):
        provider = base.DataProviderFactory(created_by=self.creator, is_network=True)
        provider.countries.set([base.CountryFactory(code="DK", name="Denmark")])
        other = base.DataProviderFactory(created_by=self.creator)
        other.countries.set([base.CountryFactory(code="FR", name="France")])
        self.assertEqual(self.ids(country="Denmark"), [provider.pk])
        self.assertEqual(self.options("country", is_network="true"), ["Denmark"])

    def test_details_cells_and_search(self):
        provider = base.DataProviderFactory(
            created_by=self.creator, name="Met office", native_name="Météo"
        )
        base.DataProviderDetailsFactory(
            created_by=self.creator,
            data_provider=provider,
            acronym="METO",
            email="a@b.c",
            provider_type=base.ProviderTypeFactory(name="Institute"),
        )
        bare = base.DataProviderFactory(created_by=self.creator, name="Bare")

        self.client.force_login(self.creator)
        rows = {row[ID]: row for row in self.get()["data"]}
        self.assertIn("Native name: Météo", rows[provider.pk][NAME])
        self.assertEqual(rows[provider.pk][2], "METO")
        self.assertEqual(rows[provider.pk][6], '<a href="mailto:a@b.c">a@b.c</a>')
        self.assertEqual(rows[provider.pk][7], "Institute")
        # without details
        self.assertEqual(rows[bare.pk][2], "-")
        self.assertEqual(rows[bare.pk][5], '<a href="tel:-">-</a>')

        self.assertEqual(self.ids(**{"search[value]": "eto"}), [provider.pk])
        self.assertEqual(self.ids(provider_type="Institute"), [provider.pk])

    def test_anonymous_columns(self):
        base.DataProviderFactory(created_by=self.creator)
        self.client.logout()
        self.assertEqual(len(self.get()["data"][0]), 8)
