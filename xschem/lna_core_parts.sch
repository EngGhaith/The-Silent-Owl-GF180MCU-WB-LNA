v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 510 -390 590 -390 {lab=#net1}
N 590 -390 640 -390 {lab=#net1}
N 610 -340 640 -340 {lab=vbias_cs_core}
N 610 -320 640 -320 {lab=vbias_cg_core}
N 970 -390 1070 -390 {lab=#net2}
N 1030 -300 1070 -300 {lab=vbias_cas_core}
N 1370 -390 1480 -390 {lab=output_cs}
N 1760 -390 1810 -390 {lab=rf_out_pad}
N 190 -390 230 -390 {lab=rf_in_pad}
N 1220 -460 1220 -430 {lab=vdd}
N 790 -460 790 -430 {lab=vdd}
N 190 -740 220 -740 {lab=vdd}
N 190 -710 220 -710 {lab=vss}
N 370 -235 370 -215 {lab=vss}
N 790 -270 790 -245 {lab=vss}
N 1220 -270 1220 -245 {lab=vss}
N 190 -610 240 -610 {lab=vbias_cg_core}
N 190 -580 235 -580 {lab=vbias_cs_core}
N 235 -580 240 -580 {lab=vbias_cs_core}
N 190 -545 240 -545 {lab=vbias_cas_core}
N 940 -390 970 -390 {lab=#net2}
N 1620 -230 1620 -205 {lab=vss}
C {lna_core_output_match.sym} 1620 -250 0 0 {name=x1}
C {lna_core_input_match.sym} 610 -240 0 1 {name=x2}
C {lna_core_cg.sym} 790 -290 0 0 {name=x3}
C {lna_core_cs.sym} 1220 -270 0 0 {name=x4}
C {lab_pin.sym} 190 -390 2 1 {name=p56 lab=rf_in_core}
C {lab_pin.sym} 190 -610 2 0 {name=p57 lab=vbias_cg_core}
C {lab_pin.sym} 190 -580 2 0 {name=p59 lab=vbias_cs_core
}
C {lab_pin.sym} 1810 -390 0 0 {name=p58 lab=rf_out_core}
C {lab_pin.sym} 190 -740 2 0 {name=p1 lab=vdd
}
C {lab_pin.sym} 190 -710 2 0 {name=p2 lab=vss
}
C {lab_pin.sym} 220 -740 2 0 {name=p11 sig_type=std_logic lab=vdd
}
C {lab_pin.sym} 220 -710 2 0 {name=p3 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 370 -215 3 0 {name=p4 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 790 -245 3 0 {name=p5 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 1220 -245 3 0 {name=p6 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 240 -610 2 0 {name=p8 sig_type=std_logic lab=vbias_cg_core
}
C {lab_pin.sym} 610 -320 0 0 {name=p9 sig_type=std_logic lab=vbias_cg_core
}
C {lab_pin.sym} 240 -580 2 0 {name=p10 sig_type=std_logic lab=vbias_cs_core
}
C {lab_pin.sym} 610 -340 0 0 {name=p12 sig_type=std_logic lab=vbias_cs_core
}
C {lab_pin.sym} 190 -545 0 1 {name=p61 lab=vbias_cas_core}
C {lab_pin.sym} 240 -545 2 0 {name=p13 sig_type=std_logic lab=vbias_cas_core}
C {lab_pin.sym} 1030 -300 0 0 {name=p14 sig_type=std_logic lab=vbias_cas_core}
C {lab_pin.sym} 790 -460 1 0 {name=p15 sig_type=std_logic lab=vdd
}
C {lab_pin.sym} 1220 -460 1 0 {name=p16 sig_type=std_logic lab=vdd
}
C {lab_pin.sym} 1620 -205 3 0 {name=p7 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 1420 -390 0 0 {name=p62 sig_type=std_logic lab=output_cs}
C {DEEMB_O.sym} 630 -760 0 0 {name=x5}
C {DEEMB_S.sym} 630 -600 0 0 {name=x6}
C {DEEMB_R.sym} 1300 -760 0 1 {name=x7}
C {DEEMB_2R.sym} 1300 -600 0 1 {name=x8}
C {DEEMB_0P5R.sym} 1300 -680 0 1 {name=x9}
C {lab_pin.sym} 1150 -580 0 0 {name=p17 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 1150 -620 0 0 {name=p18 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 1150 -660 0 0 {name=p19 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 1150 -700 0 0 {name=p20 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 1150 -740 0 0 {name=p21 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 1150 -780 0 0 {name=p22 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 780 -780 0 1 {name=p23 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 780 -740 0 1 {name=p24 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 780 -620 0 1 {name=p25 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 780 -580 0 1 {name=p26 sig_type=std_logic lab=vss
}
C {lab_pin.sym} 780 -760 2 1 {name=p27 lab=deemb_o_core}
C {lab_pin.sym} 780 -600 2 1 {name=p28 lab=deemb_s_core}
C {lab_pin.sym} 1150 -600 2 0 {name=p29 lab=deemb_2r_core}
C {lab_pin.sym} 1150 -680 2 0 {name=p30 lab=deemb_0p5r_core}
C {lab_pin.sym} 1150 -760 2 0 {name=p31 lab=deemb_r_core}
C {iopin.sym} 780 -720 2 1 {name=p32 lab=open_dummy_lvs}
C {code_shown.sym} -2000 -2000 0 0 {name=LVS_MODELS only_toplevel=true
format="tcleval( @value )"
value="
* LVS-only inductor model selection -- every coil in this hierarchy becomes
* a PDK metal resistor device instead of an inductor, so the official
* gf180mcu.lvs engine has something comparable to match against the
* layout's resistor-marker geometry (see xschem/*_model.lib for the other
* ideal/rl/snp2le simulation variants, untouched by this selection).
.lib $::env(PWD)/LEQ_model.lib lvsrm
.lib $::env(PWD)/L1_model.lib lvsrm
.lib $::env(PWD)/LSHUNT_OUT_model.lib lvsrm
.lib $::env(PWD)/LD2_model.lib lvsrm
.lib $::env(PWD)/LD4_model.lib lvsrm
.lib $::env(PWD)/pad_res.lib lvsrm
"}
C {PAD_RES_VSS.sym} 2400 -200 0 0 {name=xvss_l_1}
C {lab_pin.sym} 2300 -200 0 0 {name=lvss_l_1_p sig_type=std_logic lab=vss_l_1}
C {lab_pin.sym} 2500 -200 0 1 {name=lvss_l_1_c sig_type=std_logic lab=vss}
C {PAD_RES_VSS.sym} 2400 -360 0 0 {name=xvss_l_2}
C {lab_pin.sym} 2300 -360 0 0 {name=lvss_l_2_p sig_type=std_logic lab=vss_l_2}
C {lab_pin.sym} 2500 -360 0 1 {name=lvss_l_2_c sig_type=std_logic lab=vss}
C {PAD_RES_VSS.sym} 2400 -520 0 0 {name=xvss_l_3}
C {lab_pin.sym} 2300 -520 0 0 {name=lvss_l_3_p sig_type=std_logic lab=vss_l_3}
C {lab_pin.sym} 2500 -520 0 1 {name=lvss_l_3_c sig_type=std_logic lab=vss}
C {PAD_RES_VSS.sym} 2400 -680 0 0 {name=xvss_l_4}
C {lab_pin.sym} 2300 -680 0 0 {name=lvss_l_4_p sig_type=std_logic lab=vss_l_4}
C {lab_pin.sym} 2500 -680 0 1 {name=lvss_l_4_c sig_type=std_logic lab=vss}
C {PAD_RES_VSS.sym} 2400 -840 0 0 {name=xvss_l_5}
C {lab_pin.sym} 2300 -840 0 0 {name=lvss_l_5_p sig_type=std_logic lab=vss_l_5}
C {lab_pin.sym} 2500 -840 0 1 {name=lvss_l_5_c sig_type=std_logic lab=vss}
C {PAD_RES_VSS.sym} 2400 -1000 0 0 {name=xvss_l_6}
C {lab_pin.sym} 2300 -1000 0 0 {name=lvss_l_6_p sig_type=std_logic lab=vss_l_6}
C {lab_pin.sym} 2500 -1000 0 1 {name=lvss_l_6_c sig_type=std_logic lab=vss}
C {PAD_RES_VSS.sym} 2400 -1160 0 0 {name=xvss_t_7}
C {lab_pin.sym} 2300 -1160 0 0 {name=lvss_t_7_p sig_type=std_logic lab=vss_t_7}
C {lab_pin.sym} 2500 -1160 0 1 {name=lvss_t_7_c sig_type=std_logic lab=vss}
C {PAD_RES_VSS.sym} 2400 -1320 0 0 {name=xvss_t_8}
C {lab_pin.sym} 2300 -1320 0 0 {name=lvss_t_8_p sig_type=std_logic lab=vss_t_8}
C {lab_pin.sym} 2500 -1320 0 1 {name=lvss_t_8_c sig_type=std_logic lab=vss}
C {PAD_RES_VSS.sym} 2400 -1480 0 0 {name=xvss_t_9}
C {lab_pin.sym} 2300 -1480 0 0 {name=lvss_t_9_p sig_type=std_logic lab=vss_t_9}
C {lab_pin.sym} 2500 -1480 0 1 {name=lvss_t_9_c sig_type=std_logic lab=vss}
C {PAD_RES_VSS0.sym} 2400 -1640 0 0 {name=xvss_0}
C {lab_pin.sym} 2300 -1640 0 0 {name=lvss_0_p sig_type=std_logic lab=vss_0}
C {lab_pin.sym} 2500 -1640 0 1 {name=lvss_0_c sig_type=std_logic lab=vss}
C {PAD_RES_VDDT2.sym} 2400 -1800 0 0 {name=xvdd_t_2}
C {lab_pin.sym} 2300 -1800 0 0 {name=lvdd_t_2_p sig_type=std_logic lab=vdd_t_2}
C {lab_pin.sym} 2500 -1800 0 1 {name=lvdd_t_2_c sig_type=std_logic lab=vdd}
C {PAD_RES_OPEN.sym} 2400 -1960 0 0 {name=xvdd_t_3_open}
C {lab_pin.sym} 2300 -1960 0 0 {name=lvdd_t_3_open_p sig_type=std_logic lab=vdd_t_3_open}
C {lab_pin.sym} 2500 -1960 0 1 {name=lvdd_t_3_open_c sig_type=std_logic lab=vdd_open_lvs}
C {PAD_RES_RF.sym} 2400 -2120 0 0 {name=xrf_in_pad}
C {lab_pin.sym} 2300 -2120 0 0 {name=lrf_in_pad_p sig_type=std_logic lab=rf_in_pad}
C {lab_pin.sym} 2500 -2120 0 1 {name=lrf_in_pad_c sig_type=std_logic lab=rf_in_core}
C {PAD_RES_RF.sym} 2400 -2280 0 0 {name=xrf_out_pad}
C {lab_pin.sym} 2300 -2280 0 0 {name=lrf_out_pad_p sig_type=std_logic lab=rf_out_pad}
C {lab_pin.sym} 2500 -2280 0 1 {name=lrf_out_pad_c sig_type=std_logic lab=rf_out_core}
C {PAD_RES_BIAS.sym} 2400 -2440 0 0 {name=xvbias_cg}
C {lab_pin.sym} 2300 -2440 0 0 {name=lvbias_cg_p sig_type=std_logic lab=vbias_cg}
C {lab_pin.sym} 2500 -2440 0 1 {name=lvbias_cg_c sig_type=std_logic lab=vbias_cg_core}
C {PAD_RES_BIAS.sym} 2400 -2600 0 0 {name=xvbias_cs}
C {lab_pin.sym} 2300 -2600 0 0 {name=lvbias_cs_p sig_type=std_logic lab=vbias_cs}
C {lab_pin.sym} 2500 -2600 0 1 {name=lvbias_cs_c sig_type=std_logic lab=vbias_cs_core}
C {PAD_RES_BIAS.sym} 2400 -2760 0 0 {name=xvbias_cas}
C {lab_pin.sym} 2300 -2760 0 0 {name=lvbias_cas_p sig_type=std_logic lab=vbias_cas}
C {lab_pin.sym} 2500 -2760 0 1 {name=lvbias_cas_c sig_type=std_logic lab=vbias_cas_core}
C {PAD_RES_DEEMB.sym} 2400 -2920 0 0 {name=xdeemb_o}
C {lab_pin.sym} 2300 -2920 0 0 {name=ldeemb_o_p sig_type=std_logic lab=deemb_o}
C {lab_pin.sym} 2500 -2920 0 1 {name=ldeemb_o_c sig_type=std_logic lab=deemb_o_core}
C {PAD_RES_DEEMB.sym} 2400 -3080 0 0 {name=xdeemb_s}
C {lab_pin.sym} 2300 -3080 0 0 {name=ldeemb_s_p sig_type=std_logic lab=deemb_s}
C {lab_pin.sym} 2500 -3080 0 1 {name=ldeemb_s_c sig_type=std_logic lab=deemb_s_core}
C {PAD_RES_DEEMB.sym} 2400 -3240 0 0 {name=xdeemb_r}
C {lab_pin.sym} 2300 -3240 0 0 {name=ldeemb_r_p sig_type=std_logic lab=deemb_r}
C {lab_pin.sym} 2500 -3240 0 1 {name=ldeemb_r_c sig_type=std_logic lab=deemb_r_core}
C {PAD_RES_DEEMB.sym} 2400 -3400 0 0 {name=xdeemb_2r}
C {lab_pin.sym} 2300 -3400 0 0 {name=ldeemb_2r_p sig_type=std_logic lab=deemb_2r}
C {lab_pin.sym} 2500 -3400 0 1 {name=ldeemb_2r_c sig_type=std_logic lab=deemb_2r_core}
C {PAD_RES_DEEMB.sym} 2400 -3560 0 0 {name=xdeemb_0p5r}
C {lab_pin.sym} 2300 -3560 0 0 {name=ldeemb_0p5r_p sig_type=std_logic lab=deemb_0p5r}
C {lab_pin.sym} 2500 -3560 0 1 {name=ldeemb_0p5r_c sig_type=std_logic lab=deemb_0p5r_core}
C {iopin.sym} 3000 -200 0 0 {name=ppvss_l_1 lab=vss_l_1}
C {iopin.sym} 3000 -280 0 0 {name=ppvss_l_2 lab=vss_l_2}
C {iopin.sym} 3000 -360 0 0 {name=ppvss_l_3 lab=vss_l_3}
C {iopin.sym} 3000 -440 0 0 {name=ppvss_l_4 lab=vss_l_4}
C {iopin.sym} 3000 -520 0 0 {name=ppvss_l_5 lab=vss_l_5}
C {iopin.sym} 3000 -600 0 0 {name=ppvss_l_6 lab=vss_l_6}
C {iopin.sym} 3000 -680 0 0 {name=ppvss_t_7 lab=vss_t_7}
C {iopin.sym} 3000 -760 0 0 {name=ppvss_t_8 lab=vss_t_8}
C {iopin.sym} 3000 -840 0 0 {name=ppvss_t_9 lab=vss_t_9}
C {iopin.sym} 3000 -920 0 0 {name=ppvss_0 lab=vss_0}
C {iopin.sym} 3000 -1000 0 0 {name=ppvdd_t_2 lab=vdd_t_2}
C {iopin.sym} 3000 -1080 0 0 {name=ppvdd_t_3_open lab=vdd_t_3_open}
C {iopin.sym} 3000 -1960 0 0 {name=ppvdd_open_lvs lab=vdd_open_lvs}
C {iopin.sym} 3600 -200 0 0 {name=pprf_in_pad lab=rf_in_pad}
C {iopin.sym} 3600 -280 0 0 {name=pprf_out_pad lab=rf_out_pad}
C {iopin.sym} 3600 -360 0 0 {name=ppdeemb_o lab=deemb_o}
C {iopin.sym} 3600 -440 0 0 {name=ppdeemb_s lab=deemb_s}
C {iopin.sym} 3600 -520 0 0 {name=ppdeemb_2r lab=deemb_2r}
C {iopin.sym} 3600 -600 0 0 {name=ppdeemb_0p5r lab=deemb_0p5r}
C {iopin.sym} 3600 -680 0 0 {name=ppdeemb_r lab=deemb_r}
C {iopin.sym} 4200 -200 0 0 {name=ppvbias_cg lab=vbias_cg}
C {iopin.sym} 4200 -280 0 0 {name=ppvbias_cs lab=vbias_cs}
C {iopin.sym} 4200 -360 0 0 {name=ppvbias_cas lab=vbias_cas}
