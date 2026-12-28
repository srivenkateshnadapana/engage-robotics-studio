window.ROBOTICS_CATALOG = {
    "summary":  {
                    "generated_at":  "2026-12-28 18:43:49",
                    "data_root":  "D:\\RoboticsStudio",
                    "component_count":  36,
                    "model_ready_count":  29,
                    "ready_for_photo3d_count":  0,
                    "needs_cad_count":  4,
                    "needs_photos_count":  3,
                    "product_count":  67,
                    "category_count":  11
                },
    "providers":  {
                      "mode":  "hybrid",
                      "photo_to_3d":  {
                                          "active":  "cloud_api",
                                          "options":  {
                                                          "cloud_api":  {
                                                                            "provider":  "tripo3d_or_meshy",
                                                                            "api_key_env":  "PHOTO3D_API_KEY",
                                                                            "note":  "Best for this laptop (no CUDA GPU). Converts multi-angle photos into textured .glb saved permanently on D:."
                                                                        },
                                                          "cloud_gpu":  {
                                                                            "provider":  "runpod_or_colab",
                                                                            "note":  "Batch-convert many parts at once using Hunyuan3D / TRELLIS / Meshroom on rented GPU."
                                                                        },
                                                          "local":  {
                                                                        "provider":  "meshroom_or_hunyuan3d",
                                                                        "requires":  "NVIDIA RTX GPU (12-24 GB VRAM) + 32-64 GB RAM",
                                                                        "note":  "Flip to this later when you upgrade hardware for 100% offline conversion."
                                                                    }
                                                      }
                                      },
                      "ai_reasoning_and_rewriting":  {
                                                         "active":  "cloud_api",
                                                         "options":  {
                                                                         "cloud_api":  {
                                                                                           "provider":  "gemini_or_openai",
                                                                                           "api_key_env":  "AI_API_KEY",
                                                                                           "note":  "Fast, high-quality multimodal part recognition, assembly step suggestions, and Grade 1-10 rewriting."
                                                                                       },
                                                                         "local":  {
                                                                                       "provider":  "ollama",
                                                                                       "model":  "qwen2.5-vl / llama3",
                                                                                       "note":  "Switch to local once you add a dedicated GPU (or use tiny 3B-7B models slowly on CPU)."
                                                                                   }
                                                                     }
                                                     },
                      "assembly_viewer_and_renderer":  {
                                                           "active":  "local_webgl",
                                                           "options":  {
                                                                           "local_webgl":  {
                                                                                               "engine":  "three.js",
                                                                                               "note":  "Runs smoothly offline on Intel Iris Xe with .glb models."
                                                                                           },
                                                                           "local_blender":  {
                                                                                                 "engine":  "blender_python_headless",
                                                                                                 "note":  "Optional higher-quality orthographic/exploded step illustrations (CPU render)."
                                                                                             }
                                                                       }
                                                       },
                      "publishing":  {
                                         "active":  "local",
                                         "targets":  [
                                                         {
                                                             "id":  "pdf_digital",
                                                             "engine":  "typst_or_weasyprint",
                                                             "dpi":  150,
                                                             "color":  "RGB"
                                                         },
                                                         {
                                                             "id":  "pdf_print_book",
                                                             "engine":  "typst_pdf_x",
                                                             "dpi":  300,
                                                             "color":  "CMYK",
                                                             "bleed_mm":  3
                                                         },
                                                         {
                                                             "id":  "epub3",
                                                             "engine":  "pandoc_or_custom_epub",
                                                             "fixed_layout":  true
                                                         },
                                                         {
                                                             "id":  "html_interactive",
                                                             "engine":  "static_bundle_threejs"
                                                         },
                                                         {
                                                             "id":  "docx",
                                                             "engine":  "python_docx_or_pandoc"
                                                         }
                                                     ]
                                     }
                  },
    "components":  [
                       {
                           "id":  "acrylic_2wd_chassis",
                           "name":  "2WD Custom Robot Chassis Plate",
                           "category":  "chassis",
                           "preferred_3d_source":  "photo_to_3d",
                           "photo_count":  0,
                           "model_count":  0,
                           "model_files":  [

                                           ],
                           "snap_port_count":  3,
                           "min_grade":  1,
                           "safety_flags":  {

                                            },
                           "notes":  "Drop matte top/bottom/side photos (with a ruler beside it) if acrylic is clear/glossy, or use DXF/STEP.",
                           "status":  "needs_assets",
                           "path":  "D:\\RoboticsStudio\\components\\chassis\\acrylic_2wd_chassis"
                       },
                       {
                           "id":  "arduino_uno",
                           "name":  "Arduino Uno R3",
                           "category":  "controllers",
                           "preferred_3d_source":  "cad",
                           "photo_count":  0,
                           "model_count":  0,
                           "model_files":  [

                                           ],
                           "snap_port_count":  4,
                           "min_grade":  4,
                           "safety_flags":  "static_sensitive",
                           "notes":  "Use accurate STEP/GLB CAD model from manufacturer for exact pin \u0026 hole alignment.",
                           "status":  "needs_cad",
                           "path":  "D:\\RoboticsStudio\\components\\controllers\\arduino_uno"
                       },
                       {
                           "id":  "m3_screw_set",
                           "name":  "M3 Screw, Nut \u0026 Standoff Kit",
                           "category":  "fasteners",
                           "preferred_3d_source":  "cad",
                           "photo_count":  0,
                           "model_count":  0,
                           "model_files":  [

                                           ],
                           "snap_port_count":  1,
                           "min_grade":  1,
                           "safety_flags":  "small_parts_choking_warning",
                           "notes":  "Never generate screws from photos — always use parametric CAD primitives.",
                           "status":  "needs_cad",
                           "path":  "D:\\RoboticsStudio\\components\\fasteners\\m3_screw_set"
                       },
                       {
                           "id":  "ms_6way_cross_connector",
                           "name":  "Magic Straws — 6-Way Cross Connector",
                           "category":  "magic_straws",
                           "preferred_3d_source":  "cad",
                           "photo_count":  2,
                           "model_count":  1,
                           "model_files":  [
                                               "ms_6way_cross_connector.glb"
                                           ],
                           "snap_port_count":  1,
                           "min_grade":  1,
                           "safety_flags":  "small_parts_choking_warning",
                           "notes":  "Yellow 6-prong orthogonal hub (4 radial + 2 axial rounded prongs) that press-fits into hollow straw ends. Parametric CAD recommended.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\magic_straws\\ms_6way_cross_connector"
                       },
                       {
                           "id":  "ms_hollow_straw_tube",
                           "name":  "Magic Straws — Flexible Hollow Straw Tube",
                           "category":  "magic_straws",
                           "preferred_3d_source":  "cad",
                           "photo_count":  3,
                           "model_count":  1,
                           "model_files":  [
                                               "ms_hollow_straw_tube.glb"
                                           ],
                           "snap_port_count":  2,
                           "min_grade":  1,
                           "safety_flags":  "bendable_plastic",
                           "notes":  "Hollow flexible blue plastic building straw (~20 cm est. from hand scale). Parametric hollow cylinder CAD recommended for exact fit with 6-way connector.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\magic_straws\\ms_hollow_straw_tube"
                       },
                       {
                           "id":  "bo_motor_gear",
                           "name":  "BO Geared DC Motor (Dual Shaft)",
                           "category":  "motors",
                           "preferred_3d_source":  "cad",
                           "photo_count":  0,
                           "model_count":  0,
                           "model_files":  [

                                           ],
                           "snap_port_count":  3,
                           "min_grade":  1,
                           "safety_flags":  "moving_parts",
                           "notes":  "Use CAD or photo-to-3D. Standard BO motor fits most 2WD chassis slots.",
                           "status":  "needs_cad",
                           "path":  "D:\\RoboticsStudio\\components\\motors\\bo_motor_gear"
                       },
                       {
                           "id":  "li_ion_2s_holder",
                           "name":  "2S Battery Holder (7.4V)",
                           "category":  "power",
                           "preferred_3d_source":  "photo_to_3d",
                           "photo_count":  0,
                           "model_count":  0,
                           "model_files":  [

                                           ],
                           "snap_port_count":  2,
                           "min_grade":  2,
                           "safety_flags":  [
                                                "battery_polarity_warning",
                                                "adult_supervision_grades_1_3"
                                            ],
                           "notes":  "Auto-triggers polarity caution box in student manuals.",
                           "status":  "needs_assets",
                           "path":  "D:\\RoboticsStudio\\components\\power\\li_ion_2s_holder"
                       },
                       {
                           "id":  "ir_sensor_module",
                           "name":  "IR Obstacle / Line Sensor Module",
                           "category":  "sensors",
                           "preferred_3d_source":  "cad",
                           "photo_count":  0,
                           "model_count":  0,
                           "model_files":  [

                                           ],
                           "snap_port_count":  2,
                           "min_grade":  3,
                           "safety_flags":  {

                                            },
                           "notes":  "Include close-up top photo so pin labels (VCC/GND/OUT) are clear for wiring diagrams.",
                           "status":  "needs_cad",
                           "path":  "D:\\RoboticsStudio\\components\\sensors\\ir_sensor_module"
                       },
                       {
                           "id":  "sc_01_led",
                           "name":  "LED (Blue)",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  2,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_01_led.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Dark navy top plate with blue 5mm LED dome. Two round magnetic contact rings with center pins on top and bottom.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_01_led"
                       },
                       {
                           "id":  "sc_02_capacitor",
                           "name":  "CAPACITOR (1000uF 25V)",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  3,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_02_capacitor.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Dark teal top plate with orange electrolytic capacitor (25V 1000uF), clear + / - polarity and magnetic ring contacts.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_02_capacitor"
                       },
                       {
                           "id":  "sc_03_resistor",
                           "name":  "RESISTOR (330Ω)",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_03_resistor.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Green top plate with axial 330 ohm resistor (confirmed by user).",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_03_resistor"
                       },
                       {
                           "id":  "sc_04_buzzer",
                           "name":  "BUZZER",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_04_buzzer.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Green top plate with black cylindrical active buzzer. Circuit line diagram worn off photo.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_04_buzzer"
                       },
                       {
                           "id":  "sc_05_diode",
                           "name":  "DIODE",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  2,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_05_diode.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Royal blue top plate with clear + / - polarity, crisp diode line diagram, and axial diode.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_05_diode"
                       },
                       {
                           "id":  "sc_06_r_led",
                           "name":  "R LED (RGB LED)",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_06_r_led.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Royal blue top plate with single 3-color RGB LED dome exhibiting Red, Green, and Blue.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_06_r_led"
                       },
                       {
                           "id":  "sc_07_motor",
                           "name":  "MOTOR",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  3,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_07_motor.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Red top plate with blue-grey vertical-shaft DC motor. Original label upside-down; restored upright with motor circuit symbol.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_07_motor"
                       },
                       {
                           "id":  "sc_08_ldr",
                           "name":  "LDR",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_08_ldr.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Red top plate with photoresistor (light-dependent resistor). Label/diagram worn off photo.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_08_ldr"
                       },
                       {
                           "id":  "sc_09_adj_module",
                           "name":  "ADJ MODULE",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_09_adj_module.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Royal blue top plate with 2 metal hex screw-nut mounting posts and 4 center dots for external/adjustable components.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_09_adj_module"
                       },
                       {
                           "id":  "sc_10_2_jumper",
                           "name":  "2 JUMPER",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_10_2_jumper.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Royal blue 2-magnet straight conductive bridge module.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_10_2_jumper"
                       },
                       {
                           "id":  "sc_11_pot",
                           "name":  "POT",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  3,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_11_pot.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Orange top plate with knurled blue potentiometer shaft and wiper resistor line diagram.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_11_pot"
                       },
                       {
                           "id":  "sc_12_slider_switch",
                           "name":  "SLIDER SWITCH",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  2,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_12_slider_switch.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Orange top plate with black slide switch. Label/symbol worn off photo.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_12_slider_switch"
                       },
                       {
                           "id":  "sc_13_push_switch",
                           "name":  "PUSH SWITCH",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  3,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_13_push_switch.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Orange top plate with tall black momentary tactile push button. Symbol worn off photo.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_13_push_switch"
                       },
                       {
                           "id":  "sc_14_resistor_10k",
                           "name":  "RESISTOR(10K)",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_14_resistor_10k.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Royal blue top plate with axial 10k ohm resistor and crisp zigzag line diagram.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_14_resistor_10k"
                       },
                       {
                           "id":  "sc_15_3_jumper",
                           "name":  "3 JUMPER",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  4,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_15_3_jumper.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Royal blue 3-magnet straight conductive bridge module (center magnetic contact included).",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_15_3_jumper"
                       },
                       {
                           "id":  "sc_16_dc_battery",
                           "name":  "DC BATTERY",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  5,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_16_dc_battery.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "HW Hi-Watt 9V 6F22 DC battery.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_16_dc_battery"
                       },
                       {
                           "id":  "sc_17_fan",
                           "name":  "FAN",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  2,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_17_fan.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Yellow translucent 4-blade propeller press-fits onto MOTOR shaft.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_17_fan"
                       },
                       {
                           "id":  "sc_18_usb_cable",
                           "name":  "USB CABLE",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  4,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_18_usb_cable.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Black USB-A male cable splitting to red (+) blue magnetic ring and black (-) black magnetic ring.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_18_usb_cable"
                       },
                       {
                           "id":  "sc_19_battery_otg_socket",
                           "name":  "BATTERY OTG SOCKET",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  2,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_19_battery_otg_socket.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "White USB-A female socket wired (red/black) to blue 9V battery snap clip.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_19_battery_otg_socket"
                       },
                       {
                           "id":  "sc_20_jumper_wire",
                           "name":  "JUMPER WIRE",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_20_jumper_wire.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Flexible blue jumper wire terminated with 2 round blue magnetic contact rings.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_20_jumper_wire"
                       },
                       {
                           "id":  "sc_21_magnet_base_plate",
                           "name":  "MAGNET BASE PLATE",
                           "category":  "smart_circuit",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "sc_21_magnet_base_plate.glb"
                                           ],
                           "snap_port_count":  0,
                           "min_grade":  1,
                           "safety_flags":  "small_magnets_warning",
                           "notes":  "Yellow 9x7 magnetic baseplate with 63 circular magnetic contact pads.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_circuit\\sc_21_magnet_base_plate"
                       },
                       {
                           "id":  "ss_cclip_connector_rods",
                           "name":  "Smart Sticks — C-Clip Connector Rods (Long / Medium / Short)",
                           "category":  "smart_sticks",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "ss_cclip_connector_rods.glb"
                                           ],
                           "snap_port_count":  2,
                           "min_grade":  1,
                           "safety_flags":  "small_parts_choking_warning",
                           "notes":  "Dual-ended C-clip barbell rods that snap onto tubular edges of stars, triangles, circles, and squares (or perpendicular to each other).",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_sticks\\ss_cclip_connector_rods"
                       },
                       {
                           "id":  "ss_circle_ring_set",
                           "name":  "Smart Sticks — Circle / Ring Frames (Large \u0026 Small)",
                           "category":  "smart_sticks",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "ss_circle_ring_set.glb"
                                           ],
                           "snap_port_count":  1,
                           "min_grade":  1,
                           "safety_flags":  {

                                            },
                           "notes":  "Circular torus rings (large orange-red, small pink) used as wheels, Ferris wheel rims, rotor hubs, gears, and mandala centers.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_sticks\\ss_circle_ring_set"
                       },
                       {
                           "id":  "ss_square_frame_set",
                           "name":  "Smart Sticks — Square Frames (Large \u0026 Small)",
                           "category":  "smart_sticks",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "ss_square_frame_set.glb"
                                           ],
                           "snap_port_count":  1,
                           "min_grade":  1,
                           "safety_flags":  {

                                            },
                           "notes":  "Square tubular frames (large sharp dark blue, small rounded yellow) used for house walls, chairs, cubes, chassis beds, and towers.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_sticks\\ss_square_frame_set"
                       },
                       {
                           "id":  "ss_star_frame_set",
                           "name":  "Smart Sticks — 5-Point Star Frames (Large \u0026 Small)",
                           "category":  "smart_sticks",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "ss_star_frame_set.glb"
                                           ],
                           "snap_port_count":  1,
                           "min_grade":  1,
                           "safety_flags":  {

                                            },
                           "notes":  "Open hollow 5-point star frames (one large sharp-corner pink star, one small rounded blue star) compatible with C-clip rods.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_sticks\\ss_star_frame_set"
                       },
                       {
                           "id":  "ss_triangle_frame_set",
                           "name":  "Smart Sticks — Triangle Frames (Large \u0026 Small)",
                           "category":  "smart_sticks",
                           "preferred_3d_source":  "cad",
                           "photo_count":  1,
                           "model_count":  1,
                           "model_files":  [
                                               "ss_triangle_frame_set.glb"
                                           ],
                           "snap_port_count":  1,
                           "min_grade":  1,
                           "safety_flags":  {

                                            },
                           "notes":  "Rigid triangular frames (large sharp blue, small rounded yellow) ideal for pitched roofs, trusses, bicycle frames, and pyramids.",
                           "status":  "model_ready",
                           "path":  "D:\\RoboticsStudio\\components\\smart_sticks\\ss_triangle_frame_set"
                       },
                       {
                           "id":  "bo_wheel_65mm",
                           "name":  "65mm Rubber Robot Wheel",
                           "category":  "wheels",
                           "preferred_3d_source":  "photo_to_3d",
                           "photo_count":  0,
                           "model_count":  0,
                           "model_files":  [

                                           ],
                           "snap_port_count":  1,
                           "min_grade":  1,
                           "safety_flags":  {

                                            },
                           "notes":  "Great candidate for multi-angle Photo-to-3D if using a custom tread/color.",
                           "status":  "needs_assets",
                           "path":  "D:\\RoboticsStudio\\components\\wheels\\bo_wheel_65mm"
                       },
                       {
                           "id":  "jumper_wire_set",
                           "name":  "Color-Coded Jumper Wires (M-F / M-M / F-F)",
                           "category":  "wiring",
                           "preferred_3d_source":  "procedural",
                           "photo_count":  0,
                           "model_count":  0,
                           "model_files":  [

                                           ],
                           "snap_port_count":  2,
                           "min_grade":  2,
                           "safety_flags":  {

                                            },
                           "notes":  "Rendered procedurally as curved color-coded cables in 3D assembly \u0026 wiring diagrams.",
                           "status":  "procedural_ready",
                           "path":  "D:\\RoboticsStudio\\components\\wiring\\jumper_wire_set"
                       }
                   ],
    "products":  [
                     {
                         "id":  "line_follower_bot",
                         "name":  "Smart Line Follower Robot",
                         "category":  "line_following",
                         "difficulty":  "beginner-intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6,
                                                    7,
                                                    8
                                                ],
                         "estimated_time_minutes":  60,
                         "bom_total":  8,
                         "bom_models_ready":  1,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  0,
                         "step_count":  6,
                         "assembly_status":  "draft_template",
                         "path":  "D:\\RoboticsStudio\\products\\line_following\\line_follower_bot"
                     },
                     {
                         "id":  "ms_2d_3d_geometry_lab",
                         "name":  "2D Shapes to 3D Solids Lab (Cube vs. Pyramid)",
                         "category":  "magic_straws",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2
                                                ],
                         "estimated_time_minutes":  30,
                         "bom_total":  2,
                         "bom_models_ready":  2,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  5,
                         "step_count":  4,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\magic_straws\\ms_2d_3d_geometry_lab"
                     },
                     {
                         "id":  "ms_ferris_wheel",
                         "name":  "Straw Ferris Wheel (A-Frame Stand)",
                         "category":  "magic_straws",
                         "difficulty":  "intermediate-advanced",
                         "recommended_grades":  3,
                         "estimated_time_minutes":  60,
                         "bom_total":  2,
                         "bom_models_ready":  2,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\magic_straws\\ms_ferris_wheel"
                     },
                     {
                         "id":  "ms_geodesic_dome",
                         "name":  "Hexagonal Geodesic Dome",
                         "category":  "magic_straws",
                         "difficulty":  "intermediate",
                         "recommended_grades":  3,
                         "estimated_time_minutes":  50,
                         "bom_total":  2,
                         "bom_models_ready":  2,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  5,
                         "step_count":  4,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\magic_straws\\ms_geodesic_dome"
                     },
                     {
                         "id":  "ms_medieval_castle",
                         "name":  "Medieval Castle with 4 Towers \u0026 Drawbridge",
                         "category":  "magic_straws",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  60,
                         "bom_total":  2,
                         "bom_models_ready":  2,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  5,
                         "step_count":  4,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\magic_straws\\ms_medieval_castle"
                     },
                     {
                         "id":  "ms_playhouse_fort",
                         "name":  "Playhouse / Team Fort Structure",
                         "category":  "magic_straws",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2
                                                ],
                         "estimated_time_minutes":  45,
                         "bom_total":  2,
                         "bom_models_ready":  2,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\magic_straws\\ms_playhouse_fort"
                     },
                     {
                         "id":  "ms_space_rocket",
                         "name":  "Towering Space Rocket with Stabilizer Fins",
                         "category":  "magic_straws",
                         "difficulty":  "beginner-intermediate",
                         "recommended_grades":  [
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  40,
                         "bom_total":  2,
                         "bom_models_ready":  2,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  5,
                         "step_count":  4,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\magic_straws\\ms_space_rocket"
                     },
                     {
                         "id":  "ms_truss_bridge",
                         "name":  "Engineering Truss Bridge (Load Challenge)",
                         "category":  "magic_straws",
                         "difficulty":  "intermediate-advanced",
                         "recommended_grades":  3,
                         "estimated_time_minutes":  55,
                         "bom_total":  2,
                         "bom_models_ready":  2,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\magic_straws\\ms_truss_bridge"
                     },
                     {
                         "id":  "ms_windmill_tower",
                         "name":  "Windmill Tower \u0026 Wind-Force Test",
                         "category":  "magic_straws",
                         "difficulty":  "intermediate",
                         "recommended_grades":  3,
                         "estimated_time_minutes":  45,
                         "bom_total":  2,
                         "bom_models_ready":  2,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\magic_straws\\ms_windmill_tower"
                     },
                     {
                         "id":  "sc_act_01_led_bulb_circuit",
                         "name":  "LED BULB CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  6,
                         "bom_models_ready":  6,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_01_led_bulb_circuit"
                     },
                     {
                         "id":  "sc_act_02_usb_fan_circuit",
                         "name":  "USB FAN CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  6,
                         "bom_models_ready":  6,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  5,
                         "step_count":  4,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_02_usb_fan_circuit"
                     },
                     {
                         "id":  "sc_act_03_torch_light_circuit",
                         "name":  "TORCH LIGHT CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_03_torch_light_circuit"
                     },
                     {
                         "id":  "sc_act_04_table_fan_circuit",
                         "name":  "TABLE FAN CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_04_table_fan_circuit"
                     },
                     {
                         "id":  "sc_act_05_laser_beam_light_circuit",
                         "name":  "LASER BEAM LIGHT CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_05_laser_beam_light_circuit"
                     },
                     {
                         "id":  "sc_act_06_hand_trimmer_circuit",
                         "name":  "HAND TRIMMER CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  6,
                         "bom_models_ready":  6,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_06_hand_trimmer_circuit"
                     },
                     {
                         "id":  "sc_act_07_rgb_led_light_circuit",
                         "name":  "RGB LED LIGHT CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_07_rgb_led_light_circuit"
                     },
                     {
                         "id":  "sc_act_08_street_light_circuit",
                         "name":  "STREET LIGHT CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  9,
                         "step_count":  8,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_08_street_light_circuit"
                     },
                     {
                         "id":  "sc_act_09_volume_control_circuit",
                         "name":  "VOLUME CONTROL CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  6,
                         "bom_models_ready":  6,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_09_volume_control_circuit"
                     },
                     {
                         "id":  "sc_act_10_refrigerator_light_circuit",
                         "name":  "REFRIGERATOR LIGHT CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_10_refrigerator_light_circuit"
                     },
                     {
                         "id":  "sc_act_11_flour_mill_safety_circuit",
                         "name":  "FLOUR MILL SAFETY CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_11_flour_mill_safety_circuit"
                     },
                     {
                         "id":  "sc_act_12_elevator_door_safety_circuit",
                         "name":  "ELEVATOR DOOR SAFETY CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  11,
                         "bom_models_ready":  11,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  12,
                         "step_count":  11,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_12_elevator_door_safety_circuit"
                     },
                     {
                         "id":  "sc_act_13_door_bell_circuit",
                         "name":  "DOOR BELL CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  6,
                         "bom_models_ready":  6,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_13_door_bell_circuit"
                     },
                     {
                         "id":  "sc_act_14_fan_regulator_circuit",
                         "name":  "FAN REGULATOR CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_14_fan_regulator_circuit"
                     },
                     {
                         "id":  "sc_act_15_2_way_staircase_light_circui",
                         "name":  "2 WAY STAIRCASE LIGHT CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  9,
                         "bom_models_ready":  9,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  10,
                         "step_count":  9,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_15_2_way_staircase_light_circui"
                     },
                     {
                         "id":  "sc_act_16_car_power_window_circuit",
                         "name":  "CAR POWER WINDOW CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_16_car_power_window_circuit"
                     },
                     {
                         "id":  "sc_act_17_2_way_bell_circuit",
                         "name":  "2 WAY BELL CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  9,
                         "step_count":  8,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_17_2_way_bell_circuit"
                     },
                     {
                         "id":  "sc_act_18_table_lamp_circuit",
                         "name":  "TABLE LAMP CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  8,
                         "step_count":  7,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_18_table_lamp_circuit"
                     },
                     {
                         "id":  "sc_act_19_piano_main_circuit",
                         "name":  "PIANO MAIN CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_19_piano_main_circuit"
                     },
                     {
                         "id":  "sc_act_20_juicer_power_circuit",
                         "name":  "JUICER POWER CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_20_juicer_power_circuit"
                     },
                     {
                         "id":  "sc_act_21_water_level_indication_circu",
                         "name":  "WATER LEVEL INDICATION CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    7,
                                                    8
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_21_water_level_indication_circu"
                     },
                     {
                         "id":  "sc_act_22_water_leak_alarm_circuit",
                         "name":  "WATER LEAK ALARM CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    7,
                                                    8
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  6,
                         "bom_models_ready":  6,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_22_water_leak_alarm_circuit"
                     },
                     {
                         "id":  "sc_act_23_conductivity_test_circuit",
                         "name":  "CONDUCTIVITY TEST CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  30,
                         "bom_total":  10,
                         "bom_models_ready":  10,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  11,
                         "step_count":  10,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_23_conductivity_test_circuit"
                     },
                     {
                         "id":  "sc_act_24_sunshine_indication_circuit",
                         "name":  "SUNSHINE INDICATION CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    7,
                                                    8
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_24_sunshine_indication_circuit"
                     },
                     {
                         "id":  "sc_act_25_sunset_indication_circuit",
                         "name":  "SUNSET INDICATION CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  9,
                         "step_count":  8,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_25_sunset_indication_circuit"
                     },
                     {
                         "id":  "sc_act_26_washing_machine_safety_circu",
                         "name":  "WASHING MACHINE SAFETY CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    7,
                                                    8
                                                ],
                         "estimated_time_minutes":  30,
                         "bom_total":  12,
                         "bom_models_ready":  12,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  12,
                         "step_count":  11,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_26_washing_machine_safety_circu"
                     },
                     {
                         "id":  "sc_act_27_sunrise_alarm_circuit",
                         "name":  "SUNRISE ALARM CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    7,
                                                    8
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  6,
                         "bom_models_ready":  6,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_27_sunrise_alarm_circuit"
                     },
                     {
                         "id":  "sc_act_28_dimmer_light_circuit",
                         "name":  "DIMMER LIGHT CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_28_dimmer_light_circuit"
                     },
                     {
                         "id":  "sc_act_29_car_seat_belt_door_warning_d",
                         "name":  "CAR SEAT BELT \u0026 DOOR WARNING DISPLAY",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  11,
                         "bom_models_ready":  11,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  15,
                         "step_count":  14,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_29_car_seat_belt_door_warning_d"
                     },
                     {
                         "id":  "sc_act_30_car_seat_belt_door_warning_a",
                         "name":  "CAR SEAT BELT \u0026 DOOR WARNING ALARM",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  11,
                         "bom_models_ready":  11,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  15,
                         "step_count":  14,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_30_car_seat_belt_door_warning_a"
                     },
                     {
                         "id":  "sc_act_31_parallel_connection_of_leds",
                         "name":  "PARALLEL CONNECTION OF LEDs",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  10,
                         "step_count":  9,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_31_parallel_connection_of_leds"
                     },
                     {
                         "id":  "sc_act_32_series_connection_of_leds",
                         "name":  "SERIES CONNECTION OF LEDs",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  8,
                         "step_count":  7,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_32_series_connection_of_leds"
                     },
                     {
                         "id":  "sc_act_33_nor_gate_application_circuit",
                         "name":  "NOR GATE APPLICATION CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "advanced",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9,
                                                    10
                                                ],
                         "estimated_time_minutes":  30,
                         "bom_total":  9,
                         "bom_models_ready":  9,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  10,
                         "step_count":  9,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_33_nor_gate_application_circuit"
                     },
                     {
                         "id":  "sc_act_34_demonstration_of_capacitor",
                         "name":  "DEMONSTRATION OF CAPACITOR",
                         "category":  "smart_circuit",
                         "difficulty":  "advanced",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9,
                                                    10
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  10,
                         "bom_models_ready":  10,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  11,
                         "step_count":  10,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_34_demonstration_of_capacitor"
                     },
                     {
                         "id":  "sc_act_35_demonstration_of_diode",
                         "name":  "DEMONSTRATION OF DIODE",
                         "category":  "smart_circuit",
                         "difficulty":  "advanced",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9,
                                                    10
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_35_demonstration_of_diode"
                     },
                     {
                         "id":  "sc_act_36_series_connection_of_resisto",
                         "name":  "SERIES CONNECTION OF RESISTORS",
                         "category":  "smart_circuit",
                         "difficulty":  "advanced",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9,
                                                    10
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  8,
                         "step_count":  7,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_36_series_connection_of_resisto"
                     },
                     {
                         "id":  "sc_act_37_parallel_connection_of_resis",
                         "name":  "PARALLEL CONNECTION OF RESISTORS",
                         "category":  "smart_circuit",
                         "difficulty":  "advanced",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9,
                                                    10
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  9,
                         "step_count":  8,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_37_parallel_connection_of_resis"
                     },
                     {
                         "id":  "sc_act_38_study_lamp_with_on_off_switc",
                         "name":  "STUDY LAMP WITH ON/OFF SWITCH",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_38_study_lamp_with_on_off_switc"
                     },
                     {
                         "id":  "sc_act_39_emergency_backup_night_light",
                         "name":  "EMERGENCY BACKUP NIGHT LIGHT",
                         "category":  "smart_circuit",
                         "difficulty":  "advanced",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9,
                                                    10
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  11,
                         "bom_models_ready":  11,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  12,
                         "step_count":  11,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_39_emergency_backup_night_light"
                     },
                     {
                         "id":  "sc_act_40_simple_security_alarm_circui",
                         "name":  "SIMPLE SECURITY ALARM CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  6,
                         "bom_models_ready":  6,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_40_simple_security_alarm_circui"
                     },
                     {
                         "id":  "sc_act_41_smart_rain_alarm_circuit",
                         "name":  "SMART RAIN ALARM CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  10,
                         "bom_models_ready":  10,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  11,
                         "step_count":  10,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_41_smart_rain_alarm_circuit"
                     },
                     {
                         "id":  "sc_act_42_soil_moisture_indicator_circ",
                         "name":  "SOIL MOISTURE INDICATOR CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  7,
                         "step_count":  6,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_42_soil_moisture_indicator_circ"
                     },
                     {
                         "id":  "sc_act_43_ceiling_fan_light_combo_circ",
                         "name":  "CEILING FAN \u0026 LIGHT COMBO CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  30,
                         "bom_total":  11,
                         "bom_models_ready":  11,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  11,
                         "step_count":  10,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_43_ceiling_fan_light_combo_circ"
                     },
                     {
                         "id":  "sc_act_44_and_gate_application_circuit",
                         "name":  "AND GATE APPLICATION CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  8,
                         "step_count":  7,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_44_and_gate_application_circuit"
                     },
                     {
                         "id":  "sc_act_45_or_gate_application_circuit",
                         "name":  "OR GATE APPLICATION CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  8,
                         "bom_models_ready":  8,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  9,
                         "step_count":  8,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_45_or_gate_application_circuit"
                     },
                     {
                         "id":  "sc_act_46_motor_direction_reversal_cir",
                         "name":  "MOTOR DIRECTION REVERSAL CIRCUIT",
                         "category":  "smart_circuit",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  15,
                         "bom_total":  6,
                         "bom_models_ready":  6,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  5,
                         "step_count":  4,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_46_motor_direction_reversal_cir"
                     },
                     {
                         "id":  "sc_act_47_capacitor_delayed_buzzer_tim",
                         "name":  "CAPACITOR DELAYED BUZZER TIMER",
                         "category":  "smart_circuit",
                         "difficulty":  "advanced",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9,
                                                    10
                                                ],
                         "estimated_time_minutes":  30,
                         "bom_total":  9,
                         "bom_models_ready":  9,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  10,
                         "step_count":  9,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_47_capacitor_delayed_buzzer_tim"
                     },
                     {
                         "id":  "sc_act_48_light_controlled_solar_fan_d",
                         "name":  "LIGHT-CONTROLLED SOLAR FAN DEMO",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    7,
                                                    8,
                                                    9
                                                ],
                         "estimated_time_minutes":  20,
                         "bom_total":  7,
                         "bom_models_ready":  7,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  6,
                         "step_count":  5,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_48_light_controlled_solar_fan_d"
                     },
                     {
                         "id":  "sc_act_49_resistor_value_comparison_la",
                         "name":  "RESISTOR VALUE COMPARISON LAB",
                         "category":  "smart_circuit",
                         "difficulty":  "intermediate",
                         "recommended_grades":  [
                                                    4,
                                                    5,
                                                    6
                                                ],
                         "estimated_time_minutes":  25,
                         "bom_total":  10,
                         "bom_models_ready":  10,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  11,
                         "step_count":  10,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_49_resistor_value_comparison_la"
                     },
                     {
                         "id":  "sc_act_50_smart_home_mini_control_boar",
                         "name":  "SMART HOME MINI CONTROL BOARD",
                         "category":  "smart_circuit",
                         "difficulty":  "advanced",
                         "recommended_grades":  [
                                                    8,
                                                    9,
                                                    10
                                                ],
                         "estimated_time_minutes":  45,
                         "bom_total":  19,
                         "bom_models_ready":  19,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  24,
                         "step_count":  23,
                         "assembly_status":  "validated_direct_snap_9x7",
                         "path":  "D:\\RoboticsStudio\\products\\smart_circuit\\sc_act_50_smart_home_mini_control_boar"
                     },
                     {
                         "id":  "ss_airplane_model",
                         "name":  "Airplane Model with Wings \u0026 Propeller Ring",
                         "category":  "smart_sticks",
                         "difficulty":  "intermediate",
                         "recommended_grades":  3,
                         "estimated_time_minutes":  40,
                         "bom_total":  4,
                         "bom_models_ready":  4,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\smart_sticks\\ss_airplane_model"
                     },
                     {
                         "id":  "ss_bicycle_model",
                         "name":  "Bicycle Model (Ring Wheels \u0026 Triangle Frame)",
                         "category":  "smart_sticks",
                         "difficulty":  "intermediate",
                         "recommended_grades":  3,
                         "estimated_time_minutes":  35,
                         "bom_total":  3,
                         "bom_models_ready":  3,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\smart_sticks\\ss_bicycle_model"
                     },
                     {
                         "id":  "ss_car_jeep_model",
                         "name":  "Open-Top Jeep / Car Frame",
                         "category":  "smart_sticks",
                         "difficulty":  "beginner-intermediate",
                         "recommended_grades":  [
                                                    2,
                                                    3
                                                ],
                         "estimated_time_minutes":  35,
                         "bom_total":  3,
                         "bom_models_ready":  3,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\smart_sticks\\ss_car_jeep_model"
                     },
                     {
                         "id":  "ss_chair_and_table",
                         "name":  "Miniature Chair \u0026 Table Set",
                         "category":  "smart_sticks",
                         "difficulty":  "beginner",
                         "recommended_grades":  1,
                         "estimated_time_minutes":  25,
                         "bom_total":  2,
                         "bom_models_ready":  2,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\smart_sticks\\ss_chair_and_table"
                     },
                     {
                         "id":  "ss_ferris_wheel_ride",
                         "name":  "Giant Ferris Wheel (Dual Rings \u0026 A-Frame)",
                         "category":  "smart_sticks",
                         "difficulty":  "intermediate-advanced",
                         "recommended_grades":  3,
                         "estimated_time_minutes":  55,
                         "bom_total":  4,
                         "bom_models_ready":  4,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\smart_sticks\\ss_ferris_wheel_ride"
                     },
                     {
                         "id":  "ss_helicopter_model",
                         "name":  "Helicopter Model with Rotor Blades",
                         "category":  "smart_sticks",
                         "difficulty":  "intermediate",
                         "recommended_grades":  3,
                         "estimated_time_minutes":  40,
                         "bom_total":  4,
                         "bom_models_ready":  4,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\smart_sticks\\ss_helicopter_model"
                     },
                     {
                         "id":  "ss_house_cottage",
                         "name":  "Frame House / Cottage with Star Gable",
                         "category":  "smart_sticks",
                         "difficulty":  "beginner",
                         "recommended_grades":  [
                                                    1,
                                                    2
                                                ],
                         "estimated_time_minutes":  35,
                         "bom_total":  4,
                         "bom_models_ready":  4,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  5,
                         "step_count":  4,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\smart_sticks\\ss_house_cottage"
                     },
                     {
                         "id":  "ss_mandala_symmetry_art",
                         "name":  "2D Symmetry Mandalas \u0026 Color Patterns",
                         "category":  "smart_sticks",
                         "difficulty":  "beginner",
                         "recommended_grades":  1,
                         "estimated_time_minutes":  25,
                         "bom_total":  4,
                         "bom_models_ready":  4,
                         "bom_missing":  [

                                         ],
                         "reference_photo_count":  0,
                         "render_count":  4,
                         "step_count":  3,
                         "assembly_status":  "fixed_parts_verified_ready",
                         "path":  "D:\\RoboticsStudio\\products\\smart_sticks\\ss_mandala_symmetry_art"
                     }
                 ],
    "curriculum":  {
                       "company_name":  "Your Robotics Company",
                       "edition":  "2026-2027",
                       "export_targets":  [
                                              "pdf_digital",
                                              "pdf_print_book",
                                              "epub3",
                                              "html_interactive",
                                              "docx"
                                          ],
                       "grades":  [
                                      {
                                          "grade":  1,
                                          "band":  "early_primary",
                                          "reading_level":  "visual_first",
                                          "categories":  [
                                                             "magic_straws",
                                                             "smart_sticks",
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "ms_2d_3d_geometry_lab",
                                                           "ms_playhouse_fort",
                                                           "ss_mandala_symmetry_art",
                                                           "ss_chair_and_table",
                                                           "ss_house_cottage",
                                                           "sc_act_01_led_bulb_circuit",
                                                           "sc_act_02_usb_fan_circuit",
                                                           "sc_act_03_torch_light_circuit",
                                                           "sc_act_04_table_fan_circuit",
                                                           "sc_act_05_laser_beam_light_circuit",
                                                           "sc_act_10_refrigerator_light_circuit",
                                                           "sc_act_13_door_bell_circuit",
                                                           "sc_act_38_study_lamp_with_on_off_switc",
                                                           "sc_act_40_simple_security_alarm_circui",
                                                           "sc_act_46_motor_direction_reversal_cir"
                                                       ],
                                          "notes":  "Visual-first 1-sentence steps, color matching, counting \u0026 basic 2D-\u003e3D shapes. Adult supervision for small connectors."
                                      },
                                      {
                                          "grade":  2,
                                          "band":  "early_primary",
                                          "reading_level":  "visual_first_with_why",
                                          "categories":  [
                                                             "magic_straws",
                                                             "smart_sticks",
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "ms_2d_3d_geometry_lab",
                                                           "ms_playhouse_fort",
                                                           "ms_space_rocket",
                                                           "ms_medieval_castle",
                                                           "ss_house_cottage",
                                                           "ss_car_jeep_model",
                                                           "sc_act_01_led_bulb_circuit",
                                                           "sc_act_02_usb_fan_circuit",
                                                           "sc_act_03_torch_light_circuit",
                                                           "sc_act_04_table_fan_circuit",
                                                           "sc_act_05_laser_beam_light_circuit",
                                                           "sc_act_06_hand_trimmer_circuit",
                                                           "sc_act_07_rgb_led_light_circuit",
                                                           "sc_act_08_street_light_circuit",
                                                           "sc_act_09_volume_control_circuit",
                                                           "sc_act_10_refrigerator_light_circuit",
                                                           "sc_act_13_door_bell_circuit",
                                                           "sc_act_38_study_lamp_with_on_off_switc",
                                                           "sc_act_40_simple_security_alarm_circui",
                                                           "sc_act_46_motor_direction_reversal_cir"
                                                       ],
                                          "notes":  "Short guided builds introducing stability, wheels \u0026 axles, symmetry, and simple push/wind tests."
                                      },
                                      {
                                          "grade":  3,
                                          "band":  "early_primary",
                                          "reading_level":  "short_guided_steps",
                                          "categories":  [
                                                             "magic_straws",
                                                             "smart_sticks",
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "ms_space_rocket",
                                                           "ms_medieval_castle",
                                                           "ms_geodesic_dome",
                                                           "ms_windmill_tower",
                                                           "ms_truss_bridge",
                                                           "ms_ferris_wheel",
                                                           "ss_car_jeep_model",
                                                           "ss_bicycle_model",
                                                           "ss_helicopter_model",
                                                           "ss_airplane_model",
                                                           "ss_ferris_wheel_ride",
                                                           "sc_act_03_torch_light_circuit",
                                                           "sc_act_04_table_fan_circuit",
                                                           "sc_act_05_laser_beam_light_circuit",
                                                           "sc_act_06_hand_trimmer_circuit",
                                                           "sc_act_07_rgb_led_light_circuit",
                                                           "sc_act_08_street_light_circuit",
                                                           "sc_act_09_volume_control_circuit",
                                                           "sc_act_10_refrigerator_light_circuit",
                                                           "sc_act_13_door_bell_circuit",
                                                           "sc_act_38_study_lamp_with_on_off_switc",
                                                           "sc_act_40_simple_security_alarm_circui",
                                                           "sc_act_46_motor_direction_reversal_cir"
                                                       ],
                                          "notes":  "Guided STEM challenges comparing triangle trusses, load capacity, wind resistance, balance, and rotational hubs."
                                      },
                                      {
                                          "grade":  4,
                                          "band":  "upper_primary",
                                          "reading_level":  "guided_steps",
                                          "categories":  [
                                                             "line_following",
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "line_follower_bot",
                                                           "sc_act_11_flour_mill_safety_circuit",
                                                           "sc_act_12_elevator_door_safety_circuit",
                                                           "sc_act_14_fan_regulator_circuit",
                                                           "sc_act_15_2_way_staircase_light_circui",
                                                           "sc_act_16_car_power_window_circuit",
                                                           "sc_act_17_2_way_bell_circuit",
                                                           "sc_act_18_table_lamp_circuit",
                                                           "sc_act_19_piano_main_circuit",
                                                           "sc_act_20_juicer_power_circuit",
                                                           "sc_act_23_conductivity_test_circuit",
                                                           "sc_act_28_dimmer_light_circuit",
                                                           "sc_act_31_parallel_connection_of_leds",
                                                           "sc_act_32_series_connection_of_leds",
                                                           "sc_act_43_ceiling_fan_light_combo_circ",
                                                           "sc_act_44_and_gate_application_circuit",
                                                           "sc_act_45_or_gate_application_circuit",
                                                           "sc_act_49_resistor_value_comparison_la"
                                                       ]
                                      },
                                      {
                                          "grade":  5,
                                          "band":  "upper_primary",
                                          "reading_level":  "guided_steps",
                                          "categories":  [
                                                             "line_following",
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "line_follower_bot",
                                                           "sc_act_11_flour_mill_safety_circuit",
                                                           "sc_act_12_elevator_door_safety_circuit",
                                                           "sc_act_14_fan_regulator_circuit",
                                                           "sc_act_15_2_way_staircase_light_circui",
                                                           "sc_act_16_car_power_window_circuit",
                                                           "sc_act_17_2_way_bell_circuit",
                                                           "sc_act_18_table_lamp_circuit",
                                                           "sc_act_19_piano_main_circuit",
                                                           "sc_act_20_juicer_power_circuit",
                                                           "sc_act_23_conductivity_test_circuit",
                                                           "sc_act_28_dimmer_light_circuit",
                                                           "sc_act_29_car_seat_belt_door_warning_d",
                                                           "sc_act_30_car_seat_belt_door_warning_a",
                                                           "sc_act_31_parallel_connection_of_leds",
                                                           "sc_act_32_series_connection_of_leds",
                                                           "sc_act_43_ceiling_fan_light_combo_circ",
                                                           "sc_act_44_and_gate_application_circuit",
                                                           "sc_act_45_or_gate_application_circuit",
                                                           "sc_act_49_resistor_value_comparison_la"
                                                       ]
                                      },
                                      {
                                          "grade":  6,
                                          "band":  "upper_primary",
                                          "reading_level":  "guided_with_why",
                                          "categories":  [
                                                             "line_following",
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "line_follower_bot",
                                                           "sc_act_15_2_way_staircase_light_circui",
                                                           "sc_act_16_car_power_window_circuit",
                                                           "sc_act_20_juicer_power_circuit",
                                                           "sc_act_23_conductivity_test_circuit",
                                                           "sc_act_29_car_seat_belt_door_warning_d",
                                                           "sc_act_30_car_seat_belt_door_warning_a",
                                                           "sc_act_31_parallel_connection_of_leds",
                                                           "sc_act_32_series_connection_of_leds",
                                                           "sc_act_43_ceiling_fan_light_combo_circ",
                                                           "sc_act_44_and_gate_application_circuit",
                                                           "sc_act_45_or_gate_application_circuit",
                                                           "sc_act_49_resistor_value_comparison_la"
                                                       ]
                                      },
                                      {
                                          "grade":  7,
                                          "band":  "middle_high",
                                          "reading_level":  "engineering_intro",
                                          "categories":  [
                                                             "line_following",
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "line_follower_bot",
                                                           "sc_act_21_water_level_indication_circu",
                                                           "sc_act_22_water_leak_alarm_circuit",
                                                           "sc_act_24_sunshine_indication_circuit",
                                                           "sc_act_25_sunset_indication_circuit",
                                                           "sc_act_26_washing_machine_safety_circu",
                                                           "sc_act_27_sunrise_alarm_circuit",
                                                           "sc_act_33_nor_gate_application_circuit",
                                                           "sc_act_34_demonstration_of_capacitor",
                                                           "sc_act_35_demonstration_of_diode",
                                                           "sc_act_36_series_connection_of_resisto",
                                                           "sc_act_37_parallel_connection_of_resis",
                                                           "sc_act_39_emergency_backup_night_light",
                                                           "sc_act_41_smart_rain_alarm_circuit",
                                                           "sc_act_42_soil_moisture_indicator_circ",
                                                           "sc_act_47_capacitor_delayed_buzzer_tim",
                                                           "sc_act_48_light_controlled_solar_fan_d"
                                                       ]
                                      },
                                      {
                                          "grade":  8,
                                          "band":  "middle_high",
                                          "reading_level":  "engineering_with_code",
                                          "categories":  [
                                                             "line_following",
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "line_follower_bot",
                                                           "sc_act_21_water_level_indication_circu",
                                                           "sc_act_22_water_leak_alarm_circuit",
                                                           "sc_act_24_sunshine_indication_circuit",
                                                           "sc_act_25_sunset_indication_circuit",
                                                           "sc_act_26_washing_machine_safety_circu",
                                                           "sc_act_27_sunrise_alarm_circuit",
                                                           "sc_act_33_nor_gate_application_circuit",
                                                           "sc_act_34_demonstration_of_capacitor",
                                                           "sc_act_35_demonstration_of_diode",
                                                           "sc_act_36_series_connection_of_resisto",
                                                           "sc_act_37_parallel_connection_of_resis",
                                                           "sc_act_39_emergency_backup_night_light",
                                                           "sc_act_41_smart_rain_alarm_circuit",
                                                           "sc_act_42_soil_moisture_indicator_circ",
                                                           "sc_act_47_capacitor_delayed_buzzer_tim",
                                                           "sc_act_48_light_controlled_solar_fan_d",
                                                           "sc_act_50_smart_home_mini_control_boar"
                                                       ]
                                      },
                                      {
                                          "grade":  9,
                                          "band":  "middle_high",
                                          "reading_level":  "engineering_full",
                                          "categories":  [
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "sc_act_25_sunset_indication_circuit",
                                                           "sc_act_33_nor_gate_application_circuit",
                                                           "sc_act_34_demonstration_of_capacitor",
                                                           "sc_act_35_demonstration_of_diode",
                                                           "sc_act_36_series_connection_of_resisto",
                                                           "sc_act_37_parallel_connection_of_resis",
                                                           "sc_act_39_emergency_backup_night_light",
                                                           "sc_act_41_smart_rain_alarm_circuit",
                                                           "sc_act_42_soil_moisture_indicator_circ",
                                                           "sc_act_47_capacitor_delayed_buzzer_tim",
                                                           "sc_act_48_light_controlled_solar_fan_d",
                                                           "sc_act_50_smart_home_mini_control_boar"
                                                       ]
                                      },
                                      {
                                          "grade":  10,
                                          "band":  "middle_high",
                                          "reading_level":  "engineering_full",
                                          "categories":  [
                                                             "smart_circuit"
                                                         ],
                                          "products":  [
                                                           "sc_act_33_nor_gate_application_circuit",
                                                           "sc_act_34_demonstration_of_capacitor",
                                                           "sc_act_35_demonstration_of_diode",
                                                           "sc_act_36_series_connection_of_resisto",
                                                           "sc_act_37_parallel_connection_of_resis",
                                                           "sc_act_39_emergency_backup_night_light",
                                                           "sc_act_47_capacitor_delayed_buzzer_tim",
                                                           "sc_act_50_smart_home_mini_control_boar"
                                                       ]
                                      }
                                  ]
                   }
};