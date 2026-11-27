"""Synthetic year for a survey-independent power and heat stress test."""


def annual(field, plant, settings, year_h, target_h, process_kW, recovery_mode=True):
    # Force two seven-day gaps with a twelve-hour solar window between. Spread remaining
    # darkness across 34 shutdowns; exact number of light hours differs by <1 h from 76%.
    total_dark = round(year_h*(1-settings["lit_fraction"]))
    extra, tail = divmod(total_dark-336,34)
    dark = [168,168]+[extra+(i<tail) for i in range(34)]
    lit_rem, tail = divmod(year_h-total_dark-12,35)
    lit = [12]+[lit_rem+(i<tail) for i in range(35)]
    pack = plant["battery_EOL_usable_internal_kWh"]
    low = soc = pack
    productive = unmet = curtailed = 0.0
    sun_energy = restart_energy = charged = discharged = hotel_energy = 0.0
    hour = 0
    for i, (night, day) in enumerate(zip(dark,lit)):
        for _ in range(night):
            need = settings["survival_kW"]/settings["discharge_efficiency"]
            supplied = min(soc,need)
            discharged += supplied
            soc -= supplied
            unmet += (need-supplied)*settings["discharge_efficiency"]
            low = min(low,soc)
            hour += 1
        restart = settings["hot_restart_kWh"]
        elevation = ("0.5","1.5","3.0")[i%3]
        profile = field["cases_by_elevation_deg"][elevation]["azimuth_samples"]
        running = False
        for _ in range(day):
            # Engineering sweep of sun azimuth, period assumed 709 h, independent of terrain.
            fraction = profile[int((hour%709)/709*len(profile))]
            power = plant["clear_lit_bus_kW"]*fraction
            sun_energy += power
            # After a common-mode outage a brief light window serves survival and
            # recharge only, keeping production communications and tooling parked.
            hotel = settings["survival_kW"] if recovery_mode and day < 24 else settings["lit_hotel_kW"]
            hotel_energy += hotel
            power -= hotel
            assert power>=0
            charge = min(settings["recharge_kW"],power,(pack-soc)/settings["charge_efficiency"])
            charged += charge
            soc += charge*settings["charge_efficiency"]
            power -= charge
            # Limit reheat power to the ordinary hot-loop allocation. An abbreviated light
            # interval may recharge only; reheat occurs only when a batch shift is possible.
            if running and power < process_kW:
                running = False
                restart = settings["hot_restart_kWh"]
            heating = (min(power, plant["warm_demand_kW"], restart)
                       if day >= 24 and productive < target_h and power >= process_kW else 0)
            restart -= heating
            restart_energy += heating
            power -= heating
            if heating == 0 and restart < 1e-8 and power >= process_kW and productive<target_h:
                running = True
                duty = min(1,target_h-productive)
                productive += duty
                power -= process_kW*duty
            curtailed += power
            hour += 1
    residual = sun_energy - (hotel_energy+charged+restart_energy+productive*process_kW+curtailed)
    assert hour==year_h and abs(residual)<1e-5
    assert abs(soc-pack-(charged*settings["charge_efficiency"]-discharged))<1e-6
    return {"schedule_basis":"constructed common-mode shadow year; 36 events; independent elevation/azimuth and horizon",
            "elapsed_h":hour,"dark_h":sum(dark),"process_h_delivered":productive,"target_h":target_h,
            "survival_unmet_kWh":unmet,"minimum_usable_internal_kWh":low,"end_usable_internal_kWh":soc,
            "sunlit_bus_kWh":sun_energy,"restart_kWh":restart_energy,"curtailed_kWh":curtailed,
            "lit_hotel_kWh":hotel_energy,"charge_input_kWh":charged,"internal_discharge_kWh":discharged,
            "sunlit_bus_balance_residual_kWh":residual}
