#!/usr/bin/env python3
"""
ENGAGE — THE YOUNGAGE | Humanized Explanations & Exact Step-by-Step Connections
for ALL 50 Smart Circuit Activities.

Tone: Warm, simple, conversational English relatable to Indian school students (Grades 1–10).
Real-life examples: ceiling fan regulator, mixer-grinder safety lock, home doorbell,
evening street light, fridge door bulb, apartment lift door, power-cut torch, car seat belt beep, etc.
"""

COMP_FRIENDLY = {
    "sc_01_led": ("Blue LED (#1)", True),
    "sc_02_capacitor": ("Capacitor 1000µF (#2)", True),
    "sc_03_resistor": ("330Ω Resistor (#3)", False),
    "sc_04_buzzer": ("Buzzer (#4)", True),
    "sc_05_diode": ("Diode (#5)", True),
    "sc_06_r_led": ("RGB 3-Color LED (#6)", True),
    "sc_07_motor": ("Motor (#7)", False),
    "sc_08_ldr": ("LDR Light Sensor (#8)", False),
    "sc_09_adj_module": ("ADJ Material Tester (#9)", False),
    "sc_10_2_jumper": ("2-Pin Jumper Bar (#10)", False),
    "sc_11_pot": ("POT Knob (#11)", False),
    "sc_12_slider_switch": ("Slider Switch (#12)", False),
    "sc_13_push_switch": ("Push Switch (#13)", False),
    "sc_14_resistor_10k": ("10KΩ Resistor (#14)", False),
    "sc_15_3_jumper": ("3-Pin Jumper Bar (#15)", False),
}

# (analogy, what_happens, why_it_works, try_this, safety_tip)
STORY_BANK = {
    1:  ("Just like the tiny indicator light on your TV set-top box or phone charger.",
         "The blue LED glows steadily as soon as you plug in the 9V battery.",
         "Electricity flows in a complete circle (loop). The 330Ω resistor acts like a speed-breaker on the road so too much current doesn't rush in and spoil the LED.",
         "Flip the LED's + and − ends once — does it still glow? Why not?",
         "Never connect an LED directly without a resistor in series."),
    2:  ("Just like a small table fan plugged into a USB power bank in summer.",
         "The yellow fan blade spins fast and pushes a cool breeze.",
         "The motor turns electrical energy from the battery into spinning motion. Electricity passes straight through the coil inside the motor.",
         "Swap the red (+) and black (−) power rings on the motor. Does the fan spin the other way?",
         "Keep fingers and loose hair away from the spinning fan blade."),
    3:  ("Like the hand torch you grab during a sudden power cut at home.",
         "The blue LED lights up only while you press and hold the push button.",
         "A push switch works like a small bridge — pressing it joins the path so current flows; letting go opens the gap and cuts the light.",
         "Try tapping out 'SOS' (3 short, 3 long, 3 short flashes) like a rescue signal!",
         "Press gently — no need to push hard on the plastic button."),
    4:  ("Just like the wall switch for your ceiling fan or tube light.",
         "Slide the switch ON and the fan keeps spinning without holding it.",
         "A slider switch locks into place! You don't have to keep your finger pressed down like a push button.",
         "Race a friend: can you switch ON/OFF smoothly without moving any magnet rings?",
         "Turn the switch OFF before unplugging the battery."),
    5:  ("Like a pointer light teachers use on a classroom smartboard or blackboard.",
         "Pressing the button gives a crisp, steady blue beam — no blinking or colour change.",
         "Unlike the RGB LED (which flashes 3 colours on its own), this single-colour LED stays bright and steady as long as you press the button.",
         "Aim the steady light on your palm — notice how bright it looks when you shade it with the other hand.",
         "Never shine bright LEDs directly into anyone's eyes."),
    6:  ("Just like a battery-powered beard trimmer or the vibration motor inside a smartphone.",
         "When you press the button, the motor hums and vibrates in your hand.",
         "Without the fan blade, the motor still spins very fast. That spinning motion turns into gentle buzzing and vibration.",
         "Hold the board lightly while pressing the button — feel how the vibration travels across the base plate.",
         "Press in short bursts so the motor stays cool."),
    7:  ("Like Diwali decorative LED rice lights that change colours on their own!",
         "One single LED glows Red, then Green, then Blue in a smooth cycle.",
         "Inside this frosted white dome sit three tiny colour chips (R, G, B) plus a mini controller that switches colours automatically.",
         "Slide the switch ON and count how many seconds it takes to cycle through Red, Green, and Blue.",
         "Always keep the 330Ω resistor in the loop to protect the RGB LED."),
    8:  ("Just like the street lights outside your house that turn ON automatically at dusk!",
         "In darkness, the blue LED glows bright. Shine a torch or sunlight on the LDR and the LED turns OFF by itself!",
         "Here the LDR sits side-by-side (parallel) with the LED after the 330Ω resistor. In bright light, the LDR becomes an easy shortcut so current skips the LED. In darkness, the LDR blocks current — forcing it through the LED!",
         "Slowly cover the LDR with your hand like evening clouds rolling in. Watch the street light wake up!",
         "Don't stare directly into a bright torch or the sun during testing."),
    9:  ("Just like turning the volume knob on a car radio or home speaker.",
         "Twist the blue POT knob to change the buzzer sound from soft to loud.",
         "The POT (potentiometer) is an adjustable resistor. Turning it up lets more current reach the buzzer, making it louder.",
         "Find the exact knob angle where the buzzer just barely starts making sound!",
         "Be kind to your classmates' ears — turn the volume down after testing."),
    10: ("Exactly like the small bulb inside your fridge that switches ON when you open the door!",
         "When the push switch is pressed (door open), the blue LED lights up cleanly.",
         "Real refrigerators use a door-frame switch. Our push button acts just like that door switch — completing the loop when triggered.",
         "Pretend your hand is the fridge door: lift it to release, press it to light the inside.",
         "Snap all magnet rings flat so the light doesn't flicker."),
    11: ("Just like a flour mill (atta chakki) where the motor won't start until the cover is locked AND main power is ON.",
         "The fan spins ONLY when BOTH the slider switch AND the push switch are ON together.",
         "Both switches stand one behind the other (in series). If even one switch is open, current hits a dead end.",
         "Turn only the slider ON — does the mill start? Now hold the push switch too!",
         "This 'two-lock' rule is how real factories protect workers' hands."),
    12: ("Just like an apartment or mall lift (elevator) that flashes a light AND rings a warning beep together.",
         "With both safety switches ON, the RGB LED flashes AND the buzzer beeps at full strength.",
         "Both outputs are wired in parallel (side by side). That way, neither steals voltage from the other — both get full power!",
         "Close only one switch first — both stay quiet. Close both together to trigger the alert.",
         "Mute or lower testing duration in quiet classrooms."),
    13: ("Just like the doorbell outside your home's main gate!",
         "Tap the push button and the buzzer rings immediately — release and it stops.",
         "A momentary push button sends a short pulse of electricity to the buzzer, making it beep only when a visitor presses it.",
         "Create a friendly 2-tap doorbell rhythm for guests!",
         "Keep the red (+) lead on the side marked '+' on the buzzer."),
    14: ("Just like the numbered regulator knob on an Indian ceiling fan (1, 2, 3, 4, 5)!",
         "Turn the blue POT knob slowly and watch the yellow fan smoothly speed up and slow down.",
         "Higher resistance holds back current (slow fan). Lower resistance opens the tap wider (fast fan).",
         "Start at minimum speed and slowly turn up — listen to the pitch of the air change!",
         "Make sure the fan sits firmly on the motor shaft before turning speed to max."),
    15: ("Like a staircase bulb where you can switch the light ON from downstairs OR upstairs.",
         "Flipping either the slider switch OR the push switch lights up the blue LED.",
         "Both switches sit side by side (parallel). Current just needs one open lane! (Note: Our kit uses SPST switches, so this works as a dual-control OR model.)",
         "Close both switches at once — does the LED get brighter or stay the same? Why?",
         "Remember: real house 2-way wiring uses SPDT switches inside the wall."),
    16: ("Just like the power window button in a car — press one way to roll UP, the opposite way to roll DOWN!",
         "Slide ON to spin the fan one way. Swap the + and − power rings to reverse spin!",
         "DC motors spin backward whenever current flows in the opposite direction through their coils.",
         "Hold a tiny strip of paper near the fan before and after swapping polarity — see which way the wind blows!",
         "Always switch OFF before swapping the power rings."),
    17: ("Like a home with two doorbell buttons — one at the front gate and one at the main door.",
         "Pressing the push button OR flipping the slider rings the exact same buzzer.",
         "Parallel switching gives electricity two separate roads to reach the buzzer.",
         "Challenge a partner to ring the bell from either 'gate' without touching the other switch.",
         "Check that both 3-pin jumper bars sit completely flat."),
    18: ("Just like a study desk lamp where you lower the brightness while reading late at night.",
         "Flip the main switch ON, then twist the POT knob to dim or brighten the LED smoothly.",
         "The slider switch acts as master power while the POT adjusts how much current passes through the LED.",
         "Set the lowest comfortable reading glow — less current also makes the battery last longer!",
         "Keep the 330Ω resistor in place even when the knob is turned all the way up."),
    19: ("Like a tiny pocket keyboard or musical buzzer toy.",
         "Hold the push button to play a note while twisting the POT knob to adjust its volume/tone.",
         "Pressing the button triggers the note; changing resistance varies the energy reaching the buzzer.",
         "Try playing a simple beat by tapping the push switch quickly!",
         "Stop pressing as soon as you finish your tune."),
    20: ("Exactly like a kitchen mixer-grinder (mixie) — it refuses to start unless the jar is locked tight!",
         "The motor spins ONLY when the main slider is ON AND the jar-lock push button is held down.",
         "Two safety switches in series force both conditions to be true before the sharp blades spin.",
         "Release the push button mid-spin — watch how fast the safety lock stops the motor!",
         "Never touch spinning blades on real kitchen appliances."),
    21: ("Just like an overhead water tank indicator on the terrace of Indian homes.",
         "When the ADJ probes touch water (or damp cotton), the blue LED lights up!",
         "Dry air is an insulator, so the gap stays open. Tap water has dissolved minerals that let a tiny electric current cross the gap.",
         "Compare a dry finger, tap water, and salty water — which makes the LED glow brightest?",
         "Keep water drops strictly on the ADJ probes — never on the 9V battery!"),
    22: ("Like a leak sensor kept near a washing machine pipe or under a kitchen sink.",
         "Even a damp drop across the ADJ gap makes the buzzer sound an instant warning.",
         "Water completes the broken circuit between the two metal probes, triggering the buzzer right away.",
         "Touch a dry tissue first (silent), then add one drop of water (alarm!).",
         "Wipe the ADJ module completely dry before storing the kit."),
    23: ("Like testing everyday school-bag items to find out which ones carry electricity!",
         "Touch a conductor (coin/foil) → BOTH the LED AND buzzer turn ON. Touch an insulator (eraser/plastic) → both stay silent!",
         "Conductors have free electrons that let current pass easily. Insulators hold electrons tight and block the flow. Parallel wiring gives both the LED and buzzer full power.",
         "Test 5 items from your pencil box (ruler, coin, sharpener blade, pencil lead, eraser) and make a chart!",
         "Never test items plugged into a wall socket — use ONLY this 9V battery kit."),
    24: ("Like a solar garden light that wakes up when morning sunlight arrives.",
         "In darkness the LED stays OFF. Shine sunlight or a phone torch on the LDR and it lights up!",
         "An LDR (Light Dependent Resistor) is huge resistance in the dark (50 kΩ) and tiny resistance in bright light (~100 Ω).",
         "Test morning window light vs. a torch vs. your desk lamp — which makes it glow brightest?",
         "Keep the battery dry and avoid leaving the plate in hot direct midday sun."),
    25: ("Just like automatic park lights and sunset porch lamps that glow when evening falls!",
         "In bright sunlight the RGB LED stays OFF. As darkness falls, it wakes up and cycles Red–Green–Blue!",
         "In parallel across the RGB LED, bright light lowers the LDR's resistance so current skips the LED. At sunset, the LDR gets high-resistance and pushes current into the RGB LED!",
         "Cup your hands around the LDR slowly like a sunset — watch the colour show begin!",
         "Use gentle light — no need to press a hot torch bulb onto the LDR."),
    26: ("Just like a front-load washing machine that checks the door latch before spinning the drum!",
         "Both door switches must be ON before the motor spins AND the RGB LED indicator lights up.",
         "The motor and RGB LED sit in parallel after both safety switches so the heavy motor never starves the light.",
         "Release the push switch while watching — both the spinning drum AND status light stop together.",
         "Remember: real washing machines stay locked for safety even after power cuts."),
    27: ("Like a natural morning alarm clock that rings when sunrise hits your bedroom window!",
         "Quiet in darkness — rings loud the moment natural sunlight or a torch shines onto the LDR.",
         "Bright light drops the LDR's resistance and wakes up the buzzer in the series loop.",
         "Hide the board inside an open box (quiet), then lift the flap toward the window!",
         "Shield the buzzer opening slightly if testing inside a small room."),
    28: ("Just like a warm bedside dimmer lamp that adjusts from night-light to reading mode.",
         "Twist the blue POT knob slowly from left to right — the LED fades smoothly from dim to bright.",
         "Changing the knob changes resistance along the track, smoothly controlling current to the LED.",
         "Draw a quick table: Knob 25%, 50%, 75%, 100% — note how bright the LED looks each time.",
         "Notice the 330Ω resistor keeps the LED safe even at 100% knob."),
    29: ("Just like the glowing seat-belt and door-open warning icons on a car dashboard!",
         "Flipping either warning switch lights up BOTH the blue LED and the RGB LED together.",
         "Each LED has its own 330Ω resistor in parallel, so both get steady, balanced current.",
         "Test Switch 1 alone, Switch 2 alone, then both — notice the brightness stays rock solid!",
         "Always buckle up in real cars, even in the back seat."),
    30: ("Like a real car that flashes a dashboard warning light AND chimes 'beep-beep!' when a door is open.",
         "Either switch turns ON both the flashing RGB LED and the buzzer alarm at full power.",
         "Parallel branches let the light and sound run side by side without slowing each other down.",
         "Notice what happens if you gently pull off one LED branch — the buzzer still works!",
         "Avoid leaving the buzzer ON continuously for long periods."),
    31: ("Just like all the bulbs and fans in your house — each gets full voltage on its own branch!",
         "Both the blue LED and RGB LED shine at full brightness together.",
         "In a parallel connection, every branch connects straight across + and −, giving each LED its own direct path.",
         "Carefully lift off one LED branch — the other LED keeps glowing brightly! That's why house lights stay ON when one bulb fuses.",
         "Every LED branch keeps its own 330Ω resistor."),
    32: ("Like old-style decorative fairy lights where one loose bulb turns off the whole string!",
         "Both LEDs share the same single line. Works brightly on the 9V battery (two LEDs together need ~6V+).",
         "In series, current visits the blue LED first and then the RGB LED. Forward voltages add up, so 5V USB is too low — our 9V battery powers both!",
         "Disconnect just one LED ring — notice the whole string turns OFF immediately.",
         "Use the 9V battery pack (not a dim 5V USB port) for this activity."),
    33: ("Like an emergency backup alarm that stays ON ONLY when all danger switches are safely OFF (0,0)!",
         "Output LED is ON ONLY when BOTH Slider and Push switches are OFF (0,0). Flip either switch ON (1) and the LED goes OFF (0)!",
         "This is a real NOR logic gate! Closing either switch creates a safe shortcut past the LED (protected by the 330Ω resistor), dropping voltage across the LED to zero.",
         "Fill in the 4-row truth table: (0,0)→1, (1,0)→0, (0,1)→0, (1,1)→0!",
         "Check that the 330Ω resistor sits at the start so closing a switch never shorts the battery."),
    34: ("Like a tiny overhead water bucket that fills up when the tap runs, then keeps trickling after you shut the tap!",
         "Hold the push switch to charge the capacitor and light the LED. Release — the LED fades out gently instead of snapping off!",
         "A capacitor stores electric charge between two metal plates. When power stops, it slowly empties that charge back through the LED.",
         "Hold the button for 1 second vs. 5 seconds — does the fade last longer?",
         "Match the capacitor's + side to the + power side — never wire it backwards!"),
    35: ("Like a one-way traffic gate on a busy Indian highway — cars go forward, never backward!",
         "With the diode's silver band pointing toward −, the LED glows. Flip it around and current stops completely!",
         "A diode lets current travel easily in only ONE direction (forward bias) and blocks it the other way (reverse bias).",
         "Flip the diode rings around — verify the LED stays completely OFF even though everything else is snapped tight.",
         "Diodes protect real phone chargers and gadgets from wrong-polarity battery mistakes."),
    36: ("Like adding two speed-breakers back-to-back on the same road — traffic slows way down!",
         "The blue LED glows VERY dimly compared to Activity #01.",
         "In series, resistances ADD up: 330Ω + 10,000Ω = 10,330Ω! Very little current can squeeze through.",
         "Compare this brightness side-by-side in your memory with Activity #01 (330Ω alone).",
         "Great proof of Ohm's Law: higher resistance = smaller current."),
    37: ("Like opening a wide second lane on a highway beside a narrow street!",
         "The blue LED shines brightly — almost identical to having just a single 330Ω resistor!",
         "In parallel, total resistance drops BELOW the smallest resistor (330Ω || 10kΩ ≈ 319Ω). Most current chooses the easier 330Ω lane.",
         "Lift the 10KΩ resistor off gently while watching — can you spot any tiny change in brightness?",
         "Never put a wire (0Ω) in parallel with a resistor — it would bypass protection."),
    38: ("Like the simple ON/OFF bedside study lamp you use during exam prep.",
         "Slide the switch ON to light your blue reading LED; slide OFF to save the battery.",
         "A toggle slider holds the circuit closed continuously so you can study hands-free.",
         "Try adding a POT knob (like #18) if you want adjustable brightness!",
         "Switch OFF after use to keep the 9V battery fresh."),
    39: ("Like an emergency stairwell light that stays glowing for a few seconds during a power cut!",
         "Press the button to charge up, then release — the 3-color RGB LED gently fades instead of going dark immediately.",
         "The diode stops stored charge from leaking backward into the battery, forcing all stored energy into the RGB LED!",
         "Try timing how many seconds the backup glow stays visible in a dim corner.",
         "Always double-check BOTH diode and capacitor polarity (+ to +)."),
    40: ("Like a simple shop-shutter or night security alarm switch.",
         "Flip the slider switch ON and the alarm buzzer sounds continuously until switched OFF.",
         "Unlike a push doorbell (#13), a slider switch latches the alarm ON even if the intruder lets go.",
         "Draw where you'd hide this switch on a locker or wooden door frame.",
         "Test in short 2-second bursts in class."),
    41: ("Like a terrace rain alarm that alerts everyone at home to rush in the drying clothes!",
         "One drop of water across the ADJ gap lights up the flashing RGB LED AND rings the buzzer together!",
         "Rainwater closes the conductive gap; parallel wiring gives both visual and sound alerts full power.",
         "Use a clean dropper or wet cotton bud to test — dry it off and watch the alarm reset!",
         "Keep water drops strictly on the metal probes — never near the battery."),
    42: ("Like a smart farming helper that tells you if a potted plant actually needs watering!",
         "Dry soil keeps the LED OFF; damp/watered soil completes the path and turns the LED ON.",
         "Water and minerals in damp soil conduct tiny electricity; dry sandy soil blocks it.",
         "Compare dry soil, slightly damp soil, and very wet soil — see the brightness jump!",
         "Wipe soil dust off the metal posts before putting the module away."),
    43: ("Just like one room switchboard running both a ceiling fan (with regulator) AND a tube light together!",
         "Flip the main slider ON: the fan spins (speed controlled by the POT!) AND the blue LED shines brightly.",
         "Parallel wiring gives the motor and LED independent lanes so slowing the fan does NOT dim the light!",
         "Turn the POT knob from 0% to 100% — watch the blue LED stay steady while the fan speed changes!",
         "Check that the fan blade clears every neighboring module."),
    44: ("Like a bank locker that opens ONLY when BOTH keys are turned together (A AND B)!",
         "The blue LED lights up ONLY when Slider Switch = ON AND Push Switch = ON.",
         "Two switches in series build a digital AND logic gate: both conditions must be TRUE (1).",
         "Record all 4 combinations: (0,0)→0, (1,0)→0, (0,1)→0, (1,1)→1!",
         "Verify polarity on the LED if it stays dark when both switches are ON."),
    45: ("Like a bus stop bell where ANY passenger pressing ANY button rings the driver's buzzer (A OR B)!",
         "The buzzer sounds if the Slider Switch is ON, OR the Push Switch is ON, OR both are ON.",
         "Two switches in parallel form a digital OR gate — either TRUE input activates the output.",
         "Complete the 4-row OR truth table and compare it with your AND gate (#44)!",
         "Press gently when testing in groups."),
    46: ("Just like reversing a toy car's wheels by flipping the battery leads!",
         "Spin the fan one way, then carefully swap the red (+) and black (−) rings to spin it backward.",
         "Inside a DC motor, reversing current reverses the magnetic push — spinning the shaft the opposite way.",
         "Stick a tiny paper flag near the fan to prove the air blows the opposite direction!",
         "Unplug the OTG socket while swapping power rings."),
    47: ("Like a microwave timer beep or delay chime that trails off softly after power cuts!",
         "Hold the button briefly, then release — the buzzer continues with a short fading beep.",
         "The capacitor acts as a mini rechargeable tank; the diode forces it to drain ONLY through the buzzer.",
         "Compare holding the button for 1 second vs. 4 seconds — notice the difference.",
         "Double-check the capacitor +/− polarity before powering up."),
    48: ("Like a solar-powered cooling fan that runs faster on sunny afternoons and stops when clouds pass!",
         "Quiet in darkness — shine bright sunlight or a torch onto the LDR to spin the yellow fan!",
         "The LDR lets far more current flow under bright light, turning light energy control into spinning wind.",
         "Use your palm like a passing cloud to pause and restart the fan smoothly.",
         "Use a bright torch indoors when testing on cloudy days."),
    49: ("A side-by-side Ohm's Law race: easy lane (330Ω) vs. tough lane (10KΩ)!",
         "The blue LED behind 330Ω glows bright while the RGB LED behind 10KΩ looks very dim.",
         "By Ohm's Law (I = V / R), a 30× bigger resistor allows roughly 30× less current to flow!",
         "Explain in one sentence why the 330Ω branch looks much brighter than the 10KΩ branch.",
         "Notice how resistor colour bands instantly tell you which value is bigger."),
    50: ("A mini smart-home control board combining lighting, fan speed, light alarm, AND backup power all on one plate!",
         "Flip the master slider ON: Zone A lights the protected blue LED, Zone B spins the speed-controlled fan, Zone C triggers the buzzer when sunlight hits the LDR, and Zone D runs the RGB LED with parallel capacitor backup!",
         "All 4 zones share one common power bus (two 3-pin jumper bars on each side) in parallel — exactly like the MCB distribution box inside an Indian home!",
         "Test each zone one by one: turn the POT knob, press the Zone C push button with light on the LDR, and flip the master switch OFF to watch Zone D fade gently!",
         "Snap every magnetic ring completely flat — Zone C & D use 3 stacked tiers, so press gently and check the black (−) ring sits in the MIDDLE slot (Level 1)!"),
}


def pad_lbl(p):
    return f"C{p[0]}, R{p[1]}"


def build_exact_steps(num, layout, has_ldr, is_dark_on):
    """Generates exact, physical, pad-by-pad connection steps from the validated 9x7 layout."""
    steps = [
        {
            "step": 1,
            "title": "Place the Yellow 9×7 Magnet Base Plate (#21) flat on your table. Find columns C0–C8 across and rows R0–R6 down.",
            "parts": ["sc_21_magnet_base_plate"],
            "tool": "hand",
            "camera": "top_ortho",
        }
    ]
    step_no = 2
    mods_sorted = sorted(layout["modules"], key=lambda m: (m.get("level", 0), m["pads"][0][1], m["pads"][0][0]))
    seen_pads = set()

    for m in mods_sorted:
        cid = m["id"]
        name, is_pol = COMP_FRIENDLY.get(cid, (cid, False))
        pads = m["pads"]
        lvl = m.get("level", 0)
        pad_str = " → ".join(pad_lbl(p) for p in pads)

        if lvl == 0:
            action = f"Place **{name}** flat on the yellow base plate at ({pad_str})."
        else:
            overlapping = [pad_lbl(p) for p in pads if tuple(p) in seen_pads]
            if overlapping:
                action = f"Snap **{name}** at ({pad_str}), pressing its magnet ring firmly ON TOP of {' & '.join(overlapping)} (Level {lvl})."
            else:
                action = f"Snap **{name}** at ({pad_str}) at Level {lvl}, aligned flat with its neighbors."
        if is_pol:
            action += f" Keep the **'+' side at ({pad_lbl(pads[0])})** and **'−' side at ({pad_lbl(pads[-1])})**."
        if m.get("fan"):
            action += " Press the **Yellow Fan Blade (#17)** snugly onto the motor shaft."

        # Strip markdown bold from step title so plain HTML/UI text stays clean; publisher formats nicely
        steps.append({
            "step": step_no,
            "title": action.replace("**", ""),
            "parts": [cid] + (["sc_17_fan"] if m.get("fan") else []),
            "tool": "hand",
            "camera": "top_iso" if lvl == 0 else "front_iso",
        })
        for p in pads:
            seen_pads.add(tuple(p))
        step_no += 1

    # Exact power ring mounting step (TOP / UNDER / BETWEEN!)
    pm = layout.get("pos_mount", "top").upper()
    nm = layout.get("neg_mount", "top").upper()
    seat_txt = {
        "TOP": "ON TOP of the module magnet ring",
        "UNDER": "UNDERNEATH the elevated module (flat on the yellow base plate)",
        "BETWEEN": "IN BETWEEN the bottom and top stacked rings (middle slot)",
    }
    steps.append({
        "step": step_no,
        "title": f"Attach USB Power Cable (#18): snap RED (+) ring {seat_txt.get(pm, pm)} at ({pad_lbl(layout['pos'])}) [{pm}], and BLACK (−) ring {seat_txt.get(nm, nm)} at ({pad_lbl(layout['neg'])}) [{nm}].",
        "parts": ["sc_18_usb_cable"],
        "tool": "hand",
        "camera": "front_iso",
    })
    step_no += 1

    if num == 33:
        test_line = "Plug 9V Battery (#16) → OTG Socket (#19) → USB-A plug. Leave BOTH switches OFF (0,0) — LED turns ON! Press either switch to verify LED turns OFF (NOR truth table)."
    elif is_dark_on:
        test_line = "Plug 9V Battery (#16) → OTG Socket (#19) → USB-A plug. In Darkness, the LED glows ON by itself! Shine sunlight or a torch on the LDR to watch it turn OFF."
    elif has_ldr:
        test_line = "Plug 9V Battery (#16) → OTG Socket (#19) → USB-A plug. In Darkness it stays OFF — shine sunlight or a torch onto the LDR to trigger it!"
    else:
        test_line = "Plug 9V Battery (#16) → OTG Socket (#19) → USB-A plug. Check that all rings sit flat, then operate your switch/knob/sensor and observe!"

    steps.append({
        "step": step_no,
        "title": test_line,
        "parts": ["sc_19_battery_otg_socket", "sc_16_dc_battery"],
        "tool": "hand",
        "camera": "hero_iso",
    })
    return steps
