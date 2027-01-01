# S55 analysis plan

All questions remain open. See the [baseline](baseline.md) for sources D1, D2, B1 and V1. The first step is an offline review. Preserve the existing three-slot calibration and its settings.

## Proposed four-slot layout

These are working roles for a **separate project**. Slot numbers here do not refer to the current tune. Start with one road calibration and leave the other slots inactive until their purpose and behavior can be verified.

| Proposed slot | Role | What would justify enabling it |
|---|---|---|
| 1 | Road | A progressive, predictable response with a milder midrange than the existing slot 3. This is the first candidate. |
| 2 | Low grip | A distinct, repeatable reduction in response, if the relevant controls are switchable. This cannot replace stability control. |
| 3 | High revs | A reason to hold a gear without the current midrange surge. Keep only if data supports a useful difference from Road without chasing boost at high rpm. |
| 4 | Reserve | Leave unused until there is a specific comparison to make. Any additional calibration needs its own review. |

BM3 documents a matching CustomROM base and a subset of switchable tables. The precise list depends on the software. A slot with factory values in those tables still shares common settings. It is not a factory restore or rollback mechanism. Keep the original tune and stock reference separately.

## S00 · Torque delivery and traction

The driver prefers the existing third slot to the first, yet still reports an abrupt midrange hit. Success means finer accelerator control and a progressive pull as rpm rises. Peak highway output is optional. No fixed Nm or kW target has been selected.

The owner reports wheelspin even in third and worse launches than stock. Slot, tire condition and stability-control intervention at the time are unknown. Treat the midrange surge separately from the occasional light-throttle jerk in S03.

| Question | Evidence to examine |
|---|---|
| Which gears and slots use reductions? | Match reported reductions of 30% in first and 10% in second to the actual slot and revision. Higher gears remain unknown. |
| When does the surge occur? | Compare matched gear and drive mode in the existing third slot. Align pedal, rpm, requested torque, modeled torque, boost and interventions. |
| Does the request jump first? | Distinguish a steep response to a small pedal change from rapid boost rise under a smooth request. Account for sample rate. |
| Is wheelspin documented? | Check wheel speeds and DSC activity if available. Otherwise retain it as a driver observation. |

Use the current slot 3 as the comparison point. D2 cannot establish its curve. Include driver feedback when assessing a change. Reducing the headline power or changing only the first two gears does not establish success.

## S01 · Turbocharger condition

V1 describes a sound assessment only. The next inspection should distinguish intake noise, a leak and a potential turbo issue. Record changes in noise, oil use, smoke or power. Escalate worsening symptoms for mechanical inspection before further load testing. A softer map cannot correct a mechanical fault.

Historical boost tracking and selection of a lower-output slot cannot establish current bearing condition. See the [Garrett diagnostic guide](https://www.garrettmotion.com/turbo-replacement/turbo-diagnostics/turbocharger-system-diagnostics-guide/) for general background. Component-specific limits require the applicable service data.

## S02 · Combustion, fuel and boost

Compare the last available tuning log and any later recording with the Eventuri intake. First establish which operating conditions overlap. Record an anonymous log ID, slot, revision, fuel, hardware, drive mode and known ambient conditions. Mark missing information as unknown.

Follow the [log review guide](log-review.md). For each event, capture its time range, magnitude, duration, cylinders and recurrence. Separate gear shifts and pedal transitions. Check whether the logged channels support the proposed interpretation. Protection settings remain unverified without a calibration review.

## S03 · Light-throttle jerk

Distinguish a single jolt during torque reversal from oscillation under steady pedal input. Establish whether symptoms began before or after the clutch and intake changes. Align pedal, gear, rpm, requested and modeled clutch torque, limiter state, injection and ignition. Compare against a symptom-free interval under similar conditions. Consider engine controls, driveline damping and mechanical play.

## S04 · Sport displays in the current third slot

Check whether the gauge scale, needle travel or both change. Confirm units, torque display and active slot. Use simultaneous torque and rpm for an internal consistency check as described in the log review guide. Do not change torque modeling solely to move the gauge.

## S05 · Read-only intake before any calibration work

1. Record the current DME software and calibration identifiers from **View Software IDs**. Redact VIN, account and license details.
2. Check **My Maps → Stock Tune** and the available editor actions. Confirm whether the account can open the matching CustomROM base. Document switchable tables separately from shared ones. Access to an OEM base and access to a tuner-created map are separate questions.
3. Preserve the current tune, record each slot's settings and retain its configuration export privately. An encrypted BM3 backup, an OEM virtual read BIN and a configuration export serve different purposes. None alone establishes the active custom calibration.
4. Identify a log explicitly tied to the current slot 3. Check for light throttle and transitions before interpreting the surge. Do not infer the slot from the gear.
5. Check the crank hub service report, timing verification and available fault records. Review the first candidate with an experienced S55 calibrator and validate under controlled conditions before considering further variants.

### Platform references

- [BM3 CustomROM tuning for S55 and other engines](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1969520645) describes map switching and shared settings in the documented version.
- [BM3 user manual](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651) covers software IDs, configuration, exports, the map editor and tuner setup.
