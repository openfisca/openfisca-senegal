import numpy as np
from numpy.testing import assert_allclose

from openfisca_senegal import CountryTaxBenefitSystem as SenegalTaxBenfitSystem
from openfisca_senegal.inversion import compute_bareme_retraite
from openfisca_senegal.scenarios import init_single_entity


def test_inversion_pension():
    scenario = SenegalTaxBenfitSystem().new_scenario()
    period = 2011
    nombre_de_parts_values = np.linspace(1, 5, 8 + 1)
    for nombre_de_parts_value in nombre_de_parts_values:
        init_single_entity(
            scenario,
            parent1={
                "salaire_brut": 0,
                "conjoint_a_des_revenus": False,
                "nombre_de_parts": nombre_de_parts_value,
            },
            axes=[
                [
                    {
                        "count": 1000,
                        "min": 0,
                        "max": 20e6,
                        "name": "pension_retraite_brut",
                    }
                ]
            ],
            period=period,
        )
        simulation = scenario.new_simulation()
        pension_retraite_brut = simulation.calculate("pension_retraite_brut", period)
        droit_progressif_pension_retraite = simulation.calculate("droit_progressif_pension_retraite", period)
        droit_progressif = simulation.calculate("droit_progressif", period)

        adjusted_bareme = compute_bareme_retraite(scenario.tax_benefit_system.parameters, period, nombre_de_parts_value)
        droit_progressif_adjusted = nombre_de_parts_value * adjusted_bareme.calc(
            pension_retraite_brut / nombre_de_parts_value
        )

        assert_allclose(
            droit_progressif,
            droit_progressif_adjusted,
            rtol=1e-6,
            atol=1,
        )

        assert_allclose(
            droit_progressif_pension_retraite,
            droit_progressif_adjusted,
            rtol=1e-6,
            atol=1,
        )

        # assert_allclose(
        #     marginal_rate(pension_retraite_brut - droit_progressif, pension_retraite_brut),
        #     marginal_rate(pension_retraite_brut - adjusted_bareme.calc(pension_retraite_brut), pension_retraite_brut),
        #     rtol = 1e-3,
        #     )


def _aller_retour(annee, est_cadre):
    from openfisca_core.simulation_builder import SimulationBuilder

    nets = [300_000, 1_000_000, 2_000_000, 3_500_000, 6_000_000, 15_000_000, 60_000_000]

    def simulation(tbs, variable, valeurs):
        personnes = {f"p{i}": {variable: {annee: v}, "est_cadre": {annee: est_cadre}} for i, v in enumerate(valeurs)}
        menages = {f"m{i}": {"personne_de_reference": [f"p{i}"]} for i in range(len(valeurs))}
        return SimulationBuilder().build_from_entities(tbs, {"persons": personnes, "households": menages})

    brut = simulation(SenegalTaxBenfitSystem(), "salaire", nets).calculate("salaire_brut", annee)
    net = simulation(SenegalTaxBenfitSystem(inversion=False), "salaire_brut", list(brut)).calculate(
        "salaire_net_a_payer", annee
    )
    return np.array(nets), brut, net


def test_inversion_pension_aller_retour():
    # Pension nette -> brute (inversion) -> nette (calcul direct), à partir de 2013 ; écart : arrondi au millier
    # inférieur du revenu imposable (au plus taux marginal x 1 000 F). Jusqu'à 0.29.17 la pension brute valait 0.
    from openfisca_core.simulation_builder import SimulationBuilder

    nets = [500_000, 1_800_000, 3_000_000, 4_500_000, 8_000_000, 20_000_000, 60_000_000]

    def simulation(tbs, variable, valeurs, annee):
        personnes = {f"p{i}": {variable: {annee: v}} for i, v in enumerate(valeurs)}
        menages = {f"m{i}": {"personne_de_reference": [f"p{i}"]} for i in range(len(valeurs))}
        return SimulationBuilder().build_from_entities(tbs, {"persons": personnes, "households": menages})

    for annee in ("2014", "2021", "2024"):
        brut = simulation(SenegalTaxBenfitSystem(), "pension_retraite", nets, annee).calculate(
            "pension_retraite_brut", annee
        )
        net = simulation(SenegalTaxBenfitSystem(inversion=False), "pension_retraite_brut", list(brut), annee).calculate(
            "pension_net_a_payer", annee
        )
        assert np.all(brut >= np.array(nets)) and brut[-1] > nets[-1]
        assert_allclose(net, nets, atol=500)


def test_inversion_salaire_aller_retour():
    # Net -> brut (inversion) -> net (calcul direct) ; à partir de 2013, l'écart vient de l'arrondi au millier
    # inférieur du revenu imposable dans le calcul direct (au plus taux marginal x 1 000 F).
    for annee, tolerance in (("2011", 2), ("2014", 500), ("2021", 500), ("2024", 500)):
        for est_cadre in (False, True):
            nets, brut, net = _aller_retour(annee, est_cadre)
            assert np.all(brut > nets)
            assert_allclose(net, nets, atol=tolerance)
