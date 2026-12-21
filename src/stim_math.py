import CoolProp.CoolProp as CP
import math
import numpy as np

def run_simulation(inputs):
    # If the user inputs 0.0, replace it with 1e-6 to avoid log(0) and div(0) errors
    def safe_val(val):
        try:
            val = float(val)
            return val if abs(val) > 1e-6 else 1e-6
        except:
            return 1e-6

    cycle_type = inputs.get('cycle_type', 'Tek Kademeli')
    if cycle_type == 'Kaskad':
        SoA_A = inputs.get('SoA_A', 'R134a')
        SoA_B = inputs.get('SoA_B', 'R134a')
        
        Q_buh = safe_val(inputs['Q_buh'])
        
        T_L = float(inputs['T_buh'])
        T_H = float(inputs['T_yog'])
        T_cond_B = float(inputs['T_ara_yog'])
        dT_hx = float(inputs['dT_hx'])
        T_evap_A = T_cond_B - dT_hx
        
        dT_ak_A = safe_val(inputs['dT_ak_A'])
        dT_as_A = safe_val(inputs['dT_as_A'])
        dT_ak_B = safe_val(inputs['dT_ak_B'])
        dT_as_B = safe_val(inputs['dT_as_B'])
        
        eta_komp_A = safe_val(inputs['eta_komp_A'])
        eta_komp_B = safe_val(inputs['eta_komp_B'])
        
        T_L_K = T_L + 273.15
        T_H_K = T_H + 273.15
        T_cond_B_K = T_cond_B + 273.15
        T_evap_A_K = T_evap_A + 273.15
        
        # Helper for cascade compressor model calculation
        def cascade_comp_work(fluid, h_in, s_in, P_in_kPa, P_out_kPa, eta, xx_model, mdot_ref, T_in_K):
            """Returns actual compressor outlet enthalpy h_out using specified model."""
            def safe_D(P_Pa, T_Kv, fl):
                try:
                    return CP.PropsSI('D', 'P', P_Pa, 'T', T_Kv, fl)
                except:
                    try:
                        return CP.PropsSI('D', 'P', P_Pa, 'T', T_Kv + 0.01, fl)
                    except:
                        return CP.PropsSI('D', 'P', P_Pa, 'Q', 1, fl)

            h_is = CP.PropsSI('H', 'S', s_in * 1000.0, 'P', P_out_kPa * 1000.0, fluid) / 1000.0
            cp_v = CP.PropsSI('C', 'P', P_in_kPa * 1000.0, 'Q', 1, fluid)
            cv_v = CP.PropsSI('O', 'P', P_in_kPa * 1000.0, 'Q', 1, fluid)
            k = cp_v / cv_v

            if xx_model == 1:  # Polytropic
                v_in = 1.0 / safe_D(P_in_kPa * 1000.0, T_in_K, fluid)   # actual (superheated) suction state, as in the single-stage cycle
                w = -((k/(k-1)) * P_in_kPa * v_in * (1 - (P_out_kPa / P_in_kPa)**((k-1)/k))) / eta
                return h_in + abs(w)
            elif xx_model == 2:  # First Law Adiabatic
                return h_in + (h_is - h_in) / eta
            elif xx_model == 3:  # Nelson-James 2016
                T_is_C = CP.PropsSI('T', 'P', P_out_kPa * 1000.0, 'H', h_is * 1000.0, fluid) - 273.15
                ws = (h_is - h_in) / eta
                waci = 50.0; tork = 0.65
                wf = 2.0 * math.pi * tork * waci
                v1 = 1.0 / safe_D(P_in_kPa * 1000.0, T_is_C + 273.15, fluid)
                v2 = 1.0 / safe_D(P_out_kPa * 1000.0, T_is_C + 273.15, fluid)
                Pint = math.sqrt(P_in_kPa * P_out_kPa)
                wv = math.sqrt(v1 * v2) * (P_out_kPa - Pint)   # discharge side, as in the single-stage cycle
                w = wf / mdot_ref / 1000.0 + wv + ws
                return h_in + abs(w)
            elif xx_model == 4:  # CK Lee 2013
                v_in = 1.0 / safe_D(P_in_kPa * 1000.0, T_in_K, fluid)
                w_raw = ((k/(k-1)) * P_in_kPa * v_in * (1 - (P_out_kPa/P_in_kPa)**((k-1)/k))) / eta
                hk = h_in + abs(w_raw)
                # same convention as the single-stage cycle: condensing temperature of this stage,
                # entropy of the compressed state at the discharge pressure
                T_yog_K_loc = CP.PropsSI('T', 'P', P_out_kPa * 1000.0, 'Q', 1, fluid)
                Tak_K_loc = T_in_K
                Sk = CP.PropsSI('S', 'P', P_out_kPa * 1000.0, 'H', hk * 1000.0, fluid) / 1000.0
                try:
                    w = ((hk - h_in) * 1000.0 - (Sk - s_in) * 1000.0 * (T_yog_K_loc - Tak_K_loc) / math.log(T_yog_K_loc / Tak_K_loc)) / 1000.0
                except:
                    w = abs(w_raw)
                return h_in + abs(w)
            elif xx_model == 5:  # Ramaraj 2014
                rhooil = 981.0
                D_in = CP.PropsSI('D', 'H', h_in * 1000.0, 'P', P_in_kPa * 1000.0, fluid)
                D_out = CP.PropsSI('D', 'H', h_is * 1000.0, 'P', P_out_kPa * 1000.0, fluid)
                rho1m = (rhooil * D_in) / (0.9 * rhooil + 0.1 * D_in)
                rho2m = (rhooil * D_out) / (0.9 * rhooil + 0.1 * D_out)
                n = math.log(P_out_kPa / P_in_kPa) / math.log(rho2m / rho1m)
                C17=42.29; C18=-8.066; C19=23.45; C20=28.71; C21=3352.0
                w = ((n/((n-1)*D_in))*(C17+C18*0.1+C19*0.1*0.1)*(C20*P_in_kPa+C21) * ((P_out_kPa/P_in_kPa)**((n-1)/n)-1)/1000.0) / eta
                return h_in + abs(w)
            elif xx_model == 6:  # Elgendy 2011
                T_is_C = CP.PropsSI('T', 'P', P_out_kPa * 1000.0, 'H', h_is * 1000.0, fluid) - 273.15
                T_in_C = T_in_K - 273.15
                a=-1.207E-4; b=3.277E-4; c=-9.715E-5; d=5.256E-4; e=-1.416
                Y = math.exp(a*1450 + b*P_in_kPa + c*P_out_kPa + d*T_in_C + e)   # same convention as the single-stage cycle
                ver = Y * (P_out_kPa / P_in_kPa) + 0.02
                w = (h_is - h_in)/ver + (1.0/safe_D(P_out_kPa * 1000.0, T_is_C + 273.15, fluid)) * (math.sqrt(P_in_kPa*P_out_kPa)-P_in_kPa)
                return h_in + abs(w)
            else:  # xx_model == 7 - Sisman 2023
                rhooil = 981.0
                D_in = CP.PropsSI('D', 'H', h_in * 1000.0, 'P', P_in_kPa * 1000.0, fluid)
                D_out = CP.PropsSI('D', 'H', h_is * 1000.0, 'P', P_out_kPa * 1000.0, fluid)
                rho1m = (rhooil * D_in) / (0.9 * rhooil + 0.1 * D_in)
                rho2m = (rhooil * D_out) / (0.9 * rhooil + 0.1 * D_out)
                T_is_C = CP.PropsSI('T', 'P', P_out_kPa * 1000.0, 'H', h_is * 1000.0, fluid) - 273.15
                n = math.log(P_out_kPa / P_in_kPa) / math.log(rho2m / rho1m)
                Pint = math.sqrt(P_in_kPa * P_out_kPa)
                v1 = 1.0 / safe_D(P_in_kPa * 1000.0, T_is_C + 273.15, fluid)
                v2 = 1.0 / safe_D(P_out_kPa * 1000.0, T_is_C + 273.15, fluid)
                v_int = math.sqrt(v1 * v2)
                waci = 50.0; tork = 0.65
                wf = 2.0 * math.pi * tork * waci
                w = (v_int*(P_out_kPa-Pint)/2.0 + (n/((n-1)*rho1m))*(42.0-8.0*0.1+23.0*0.1*0.1)*(14.0*P_in_kPa+1676)*((P_out_kPa/P_in_kPa)**((n-1)/n)-1)/1000.0 + eta*math.pi*tork*waci/mdot_ref/1000.0 + 0.5*(h_is-h_in)) / eta
                return h_in + abs(w)

        xx_B = int(inputs.get('comp_model_B', 2))
        xx_A = int(inputs.get('comp_model_A', 2))

        # IHX options for each stage (liquid-suction heat exchanger, adiabatic)
        ihx_A = bool(inputs.get('ihx_A', False))
        ihx_B = bool(inputs.get('ihx_B', False))
        dT_ihx_A = float(inputs.get('dT_as_IHX_A', 0.0)) if ihx_A else 0.0
        dT_ihx_B = float(inputs.get('dT_as_IHX_B', 0.0)) if ihx_B else 0.0

        def hs_PT(P_kPa, T_K, fl):
            return (CP.PropsSI('H', 'P', P_kPa * 1000.0, 'T', T_K, fl) / 1000.0,
                    CP.PropsSI('S', 'P', P_kPa * 1000.0, 'T', T_K, fl) / 1000.0)

        def stage(fl, T_ev_K, T_co_K, dT_ak, dT_as, dT_ihx):
            """Evaporator outlet (1'), IHX vapour outlet (1''), condenser outlet (3'), IHX liquid outlet (3'')."""
            Pe = CP.PropsSI('P', 'T', T_ev_K, 'Q', 1, fl) / 1000.0
            # dew-point condensing pressure, subcooling counted from the bubble point
            # (same convention as the single-stage cycle; identical for pure fluids)
            Pc = CP.PropsSI('P', 'T', T_co_K, 'Q', 1, fl) / 1000.0
            T1a = T_ev_K + dT_ak
            h1a, s1a = hs_PT(Pe, T1a, fl)
            T3a = CP.PropsSI('T', 'P', Pc * 1000.0, 'Q', 0, fl) - dT_as
            if dT_as <= 1e-5:
                h3a = CP.PropsSI('H', 'P', Pc * 1000.0, 'Q', 0, fl) / 1000.0
                s3a = CP.PropsSI('S', 'P', Pc * 1000.0, 'Q', 0, fl) / 1000.0
            else:
                h3a, s3a = hs_PT(Pc, T3a, fl)
            if dT_ihx > 1e-5:
                T3b = T3a - dT_ihx
                h3b, s3b = hs_PT(Pc, T3b, fl)
                h1b = h1a + (h3a - h3b)          # adiabatic IHX energy balance
                T1b = CP.PropsSI('T', 'P', Pe * 1000.0, 'H', h1b * 1000.0, fl)
                s1b = CP.PropsSI('S', 'P', Pe * 1000.0, 'H', h1b * 1000.0, fl) / 1000.0
            else:
                T3b, h3b, s3b = T3a, h3a, s3a
                T1b, h1b, s1b = T1a, h1a, s1a
            h4 = h3b
            s4 = CP.PropsSI('S', 'P', Pe * 1000.0, 'H', h4 * 1000.0, fl) / 1000.0
            return dict(Pe=Pe, Pc=Pc, T1a=T1a, h1a=h1a, s1a=s1a, T1b=T1b, h1b=h1b, s1b=s1b,
                        T3a=T3a, h3a=h3a, s3a=s3a, T3b=T3b, h3b=h3b, s3b=s3b, h4=h4, s4=s4)

        # --- LOWER CYCLE B ---
        b = stage(SoA_B, T_L_K, T_cond_B_K, dT_ak_B, dT_as_B, dT_ihx_B)
        P1, P2 = b['Pe'], b['Pc']
        mdot_B = Q_buh / (b['h1a'] - b['h4'])
        h2 = cascade_comp_work(SoA_B, b['h1b'], b['s1b'], P1, P2, eta_komp_B, xx_B, mdot_B, b['T1b'])
        T2_K = CP.PropsSI('T', 'P', P2 * 1000.0, 'H', h2 * 1000.0, SoA_B)
        s2 = CP.PropsSI('S', 'P', P2 * 1000.0, 'H', h2 * 1000.0, SoA_B) / 1000.0
        Q_hx = mdot_B * (h2 - b['h3a'])          # heat rejected in cascade HX

        # --- UPPER CYCLE A ---
        a = stage(SoA_A, T_evap_A_K, T_H_K, dT_ak_A, dT_as_A, dT_ihx_A)
        P5, P6 = a['Pe'], a['Pc']
        mdot_A = Q_hx / (a['h1a'] - a['h4'])
        h6 = cascade_comp_work(SoA_A, a['h1b'], a['s1b'], P5, P6, eta_komp_A, xx_A, mdot_A, a['T1b'])
        T6_K = CP.PropsSI('T', 'P', P6 * 1000.0, 'H', h6 * 1000.0, SoA_A)
        s6 = CP.PropsSI('S', 'P', P6 * 1000.0, 'H', h6 * 1000.0, SoA_A) / 1000.0

        W_comp_B = mdot_B * (h2 - b['h1b'])
        W_comp_A = mdot_A * (h6 - a['h1b'])
        W_net = W_comp_B + W_comp_A
        COP = Q_buh / W_net
        w_komp_p = W_net / mdot_B
        Q_yog = mdot_A * (h6 - a['h3a'])

        def pt(label, tr, en, T_K, P, h, s_, act=True):
            return {'label': label, 'desc_tr': tr, 'desc_en': en, 'T': T_K - 273.15, 'P': P, 'h': h, 's': s_, 'active': act}
        points = [
            pt('1', 'Alçak Çevrim Buharlaştırıcı Çıkışı', 'Low Cycle Evaporator Outlet', b['T1a'], P1, b['h1a'], b['s1a']),
            pt("1''", 'Alçak Çevrim IHX Buhar Çıkışı', 'Low Cycle IHX Vapour Outlet', b['T1b'], P1, b['h1b'], b['s1b'], ihx_B),
            pt('2', 'Alçak Çevrim Kompresör Çıkışı', 'Low Cycle Compressor Outlet', T2_K, P2, h2, s2),
            pt('3', 'Alçak Çevrim Yoğuşturucu Çıkışı', 'Low Cycle Condenser Outlet', b['T3a'], P2, b['h3a'], b['s3a']),
            pt("3''", 'Alçak Çevrim IHX Sıvı Çıkışı', 'Low Cycle IHX Liquid Outlet', b['T3b'], P2, b['h3b'], b['s3b'], ihx_B),
            pt('4', 'Alçak Çevrim Buharlaştırıcı Girişi', 'Low Cycle Evaporator Inlet', T_L_K, P1, b['h4'], b['s4']),
            pt('5', 'Yüksek Çevrim Buharlaştırıcı Çıkışı', 'High Cycle Evaporator Outlet', a['T1a'], P5, a['h1a'], a['s1a']),
            pt("5''", 'Yüksek Çevrim IHX Buhar Çıkışı', 'High Cycle IHX Vapour Outlet', a['T1b'], P5, a['h1b'], a['s1b'], ihx_A),
            pt('6', 'Yüksek Çevrim Kompresör Çıkışı', 'High Cycle Compressor Outlet', T6_K, P6, h6, s6),
            pt('7', 'Yüksek Çevrim Yoğuşturucu Çıkışı', 'High Cycle Condenser Outlet', a['T3a'], P6, a['h3a'], a['s3a']),
            pt("7''", 'Yüksek Çevrim IHX Sıvı Çıkışı', 'High Cycle IHX Liquid Outlet', a['T3b'], P6, a['h3b'], a['s3b'], ihx_A),
            pt('8', 'Yüksek Çevrim Buharlaştırıcı Girişi', 'High Cycle Evaporator Inlet', T_evap_A_K, P5, a['h4'], a['s4']),
        ]

        res = {
            'cycle_type': 'Kaskad',
            'EER': COP,
            'EER_p': COP,
            'W_comp_p': w_komp_p,
            'w_komp': w_komp_p,
            'Q_buh': b['h1a'] - b['h4'],
            'mdot': mdot_B,
            'mdot_A': mdot_A,
            'mdot_B': mdot_B,
            'W_comp_A_kw': W_comp_A,
            'W_comp_B_kw': W_comp_B,
            'W_net_kw': W_net,
            'Q_hx_kw': Q_hx,
            'Q_yog_kw': Q_yog,
            'ihx_A': ihx_A,
            'ihx_B': ihx_B,
            'P_buh_c': P1,
            'P_yog': P6,
            'P_mid_A': P5,
            'P_mid_B': P2,
            'points': points,
            'SoA_A': SoA_A,
            'SoA_B': SoA_B,
            'h_kv': b['h4'],
            'h_yog_c': a['h3b'],
            'h_komp_c': h6,
            'T_yog': T_H,
            'T6': T_L
        }
        return res

    SoA = inputs['SoA']
    Q_buh = safe_val(inputs['Q_buh'])
    T_buh = float(inputs['T_buh']) # Temp can be 0 C
    T_yog = float(inputs['T_yog']) # Temp can be 0 C
    dT_ak = safe_val(inputs['dT_ak'])
    dT_as = safe_val(inputs['dT_as'])
    
    ihx_enabled = inputs.get('ihx_enabled', False)
    if not ihx_enabled:
        dT_as_IHX = 0.0001
        h_l = 0.0
    else:
        dT_as_IHX = safe_val(inputs['dT_as_IHX'])
        h_l = float(inputs['h_l'])
        
    D_ic = safe_val(inputs['D_ic'])
    D_dis = safe_val(inputs['D_dis'])
    kb = safe_val(inputs['kb'])
    eta_komp = safe_val(inputs['eta_komp'])
    xx = int(inputs['comp_model'])
    
    n_poly_str = inputs.get('n_poly', '').strip()
    custom_n = None
    if n_poly_str:
        try:
            custom_n = float(n_poly_str)
        except:
            custom_n = None

    Tak = T_buh + dT_ak
    P_k = CP.PropsSI('PCRIT', SoA) / 1000.0
    T_k = CP.PropsSI('TCRIT', SoA) - 273.15
    
    T_buh_K = T_buh + 273.15
    T_yog_K = T_yog + 273.15
    Tak_K = Tak + 273.15
    
    H_sivi = CP.PropsSI('H', 'T', T_buh_K, 'Q', 0, SoA) / 1000.0
    H_buhar = CP.PropsSI('H', 'T', T_buh_K, 'Q', 1, SoA) / 1000.0
    S_sivi = CP.PropsSI('S', 'T', T_buh_K, 'Q', 0, SoA) / 1000.0
    S_buhar = CP.PropsSI('S', 'T', T_buh_K, 'Q', 1, SoA) / 1000.0

    # Yoğuşturucu
    T_crit_K = CP.PropsSI('TCRIT', SoA)
    P_crit_kPa = CP.PropsSI('PCRIT', SoA) / 1000.0

    if T_yog_K >= T_crit_K - 0.1:
        # Transcritical gas cooling logic
        if SoA.upper() in ['R744', 'CARBON DIOXIDE', 'CARBONDIOXIDE']:
            P_yog = (2.6 * T_yog + 7.54) * 100.0 # Liao et al. approx optimum pressure
            if P_yog < P_crit_kPa:
                P_yog = P_crit_kPa * 1.05
        else:
            P_yog = P_crit_kPa * 1.2
            
        T_bubble_yog_K = T_yog_K
        h_yog_c = CP.PropsSI('H', 'P', P_yog * 1000.0, 'T', T_yog_K, SoA) / 1000.0
        s_yog_c = CP.PropsSI('S', 'P', P_yog * 1000.0, 'T', T_yog_K, SoA) / 1000.0
        
        T_as_K = T_yog_K - dT_as
        T_as = T_as_K - 273.15
        P_as = P_yog
        H_as = CP.PropsSI('H', 'P', P_as * 1000.0, 'T', T_as_K, SoA) / 1000.0
        S_as = CP.PropsSI('S', 'P', P_as * 1000.0, 'T', T_as_K, SoA) / 1000.0
    else:
        # Subcritical condensation logic
        P_yog = CP.PropsSI('P', 'T', T_yog_K, 'Q', 1, SoA) / 1000.0
        h_yog_c = CP.PropsSI('H', 'P', P_yog * 1000.0, 'Q', 0, SoA) / 1000.0
        s_yog_c = CP.PropsSI('S', 'P', P_yog * 1000.0, 'Q', 0, SoA) / 1000.0
        
        T_bubble_yog_K = CP.PropsSI('T', 'P', P_yog * 1000.0, 'Q', 0, SoA)
        T_as_K = T_bubble_yog_K - dT_as
        T_as = T_as_K - 273.15
        P_as = P_yog
        
        if dT_as <= 1e-5:
            H_as = h_yog_c
            S_as = s_yog_c
        else:
            H_as = CP.PropsSI('H', 'P', P_as * 1000.0, 'T', T_as_K, SoA) / 1000.0
            S_as = CP.PropsSI('S', 'P', P_as * 1000.0, 'T', T_as_K, SoA) / 1000.0
    
    # Buharlaştırıcı
    P_buh = CP.PropsSI('P', 'T', T_buh_K, 'Q', 1, SoA) / 1000.0
    P_buh_c = P_buh
    
    h_buh_sv = CP.PropsSI('H', 'P', P_buh_c * 1000.0, 'Q', 0, SoA) / 1000.0
    del_h = h_yog_c - h_buh_sv
    h_buh_g = h_buh_sv + del_h
    s_buh_sv = CP.PropsSI('S', 'P', P_buh_c * 1000.0, 'Q', 0, SoA) / 1000.0
    del_s = S_as - s_buh_sv
    s_buh_g = s_buh_sv + del_s
    
    h_buh_c = CP.PropsSI('H', 'P', P_buh_c * 1000.0, 'Q', 1, SoA) / 1000.0
    s_buh_c = CP.PropsSI('S', 'P', P_buh_c * 1000.0, 'Q', 1, SoA) / 1000.0
    
    # Aşırı kızdırma
    if dT_ak <= 1e-5:
        s_ak = s_buh_c
        h_ak = h_buh_c
        P_ak = P_buh_c
        s_buh = s_buh_c
        P_so = P_ak
    else:
        s_ak = CP.PropsSI('S', 'T', Tak_K, 'P', P_buh_c * 1000.0, SoA) / 1000.0
        s_buh = s_buh_c
        h_ak = CP.PropsSI('H', 'S', s_ak * 1000.0, 'T', Tak_K, SoA) / 1000.0
        P_ak = CP.PropsSI('P', 'T', Tak_K, 'S', s_ak * 1000.0, SoA) / 1000.0
        P_so = P_ak
    
    # Kütlesel Debi
    mdot = Q_buh/(h_buh_c-h_buh_g)
    
    # İç Isı Değiştiricisi
    T4 = T_as
    T5 = T4 - dT_as_IHX
    T10 = Tak
    T4_K = T4 + 273.15
    T5_K = T5 + 273.15
    T10_K = T10 + 273.15
    Tf_si = (T4 + T5) / 2.0 + 273.15
    P_si = P_as
    
    if dT_as_IHX <= 1e-5:
        H5 = H_as
        S5 = S_as
    else:
        H5 = CP.PropsSI('H', 'P', P_si * 1000.0, 'T', T5_K, SoA) / 1000.0
        S5 = CP.PropsSI('S', 'P', P_si * 1000.0, 'T', T5_K, SoA) / 1000.0
    
    def safe_prop(prop, p1, v1, p2, v2, fluid, default):
        try:
            return CP.PropsSI(prop, p1, v1, p2, v2, fluid)
        except Exception:
            return default

    def safe_D_PT(P_Pa, T_K, fluid):
        try:
            return CP.PropsSI('D', 'P', P_Pa, 'T', T_K, fluid)
        except:
            try:
                return CP.PropsSI('D', 'P', P_Pa, 'T', T_K + 0.01, fluid)
            except:
                try:
                    return CP.PropsSI('D', 'P', P_Pa, 'Q', 1, fluid)
                except:
                    return 1.0

    cp_si = safe_prop('C', 'P', P_si * 1000.0, 'T', Tf_si, SoA, 1000.0)
    rho_si = safe_prop('D', 'P', P_si * 1000.0, 'T', Tf_si, SoA, 1.0)
    mu_si = safe_prop('V', 'P', P_si * 1000.0, 'T', Tf_si, SoA, 1e-4)
    k_si = safe_prop('L', 'P', P_si * 1000.0, 'T', Tf_si, SoA, 0.1)
    k_si = max(k_si, 1e-6)  # Avoid division by zero
    Pr_si = mu_si * cp_si / k_si
    
    V_si = mdot / (rho_si * math.pi * (D_dis - D_ic)**2 / 4.0)
    Re_si = V_si * (D_dis - D_ic) * rho_si / mu_si
    Q_si = mdot * (H_as - H5) * 1000.0   # enthalpy-based IHX balance
    Q_so = h_l * Q_si
    
    h10 = h_ak
    h1_1000 = h10 * 1000.0 + Q_so / mdot
    h1 = h1_1000/1000
    
    T1_K = CP.PropsSI('T', 'H', h1_1000, 'P', P_so * 1000.0, SoA)
    T1 = T1_K - 273.15
    S1_1000 = CP.PropsSI('S', 'P', P_so * 1000.0, 'H', h1_1000, SoA)
    S1 = S1_1000 / 1000.0
    # P_so remains unchanged
    
    # Heat Exch correlations
    f = (0.790 * math.log(Re_si) - 1.64)**(-2) if Re_si > 1 else 0.01
    try:
        Nu_si = 0.038 * (D_dis/D_ic)**0.15 * (D_dis/D_ic - 1)**0.2 * Re_si**0.8 * Pr_si**(1/3.0) * (mu_si/8.9e-4)**0.14
    except:
        Nu_si = 100
        
    h_si = k_si * Nu_si / (D_dis - D_ic)
    
    Tf_so = (T1 + T10) / 2.0 + 273.15
    cp_so = safe_prop('C', 'P', P_so * 1000.0, 'T', Tf_so, SoA, 1000.0)
    rho_so = safe_prop('D', 'P', P_so * 1000.0, 'T', Tf_so, SoA, 1.0)
    mu_so = safe_prop('V', 'P', P_so * 1000.0, 'T', Tf_so, SoA, 1e-4)
    k_so = safe_prop('L', 'P', P_so * 1000.0, 'T', Tf_so, SoA, 0.1)
    k_so = max(k_so, 1e-6)  # Avoid division by zero
    Pr_so = mu_so * cp_so / k_so
    V_so = mdot / (rho_so * math.pi * (D_ic**2) / 4.0)
    Re_so = V_so * D_ic * rho_so / mu_so
    
    try:
        ksi = (1.8 * math.log10(Re_so) - 1.5)**(-2)
        Nu_so = ((ksi/8)*Re_so*Pr_so/(1+12.7*math.sqrt(ksi/8)*(Pr_so**(2/3)-1))) * (1+(D_ic/0.41)**(2/3))
    except:
        Nu_so = 100
        
    h_so = k_so * Nu_so / D_ic
    U = 1.0 / (1.0/max(h_si, 1e-6) + (D_ic/2.0/kb)*math.log(D_dis/D_ic) + (D_ic/D_dis)*1.0/max(h_so, 1e-6))
    
    try:
        dT_log = ((T4-T1) - (T5-T10)) / math.log(max((T4-T1)/(T5-T10), 1e-6))
    except:
        dT_log = (T4-T1 + T5-T10)/2.0
        
    A = Q_si / max(dT_log * U, 1e-6)
    L = A / (math.pi * D_ic)
    
    H1 = CP.PropsSI('H', 'P', P_so * 1000.0, 'T', T1_K, SoA) / 1000.0
    # H5 and S5 are already computed above
    
    mdot = Q_buh / max(h10 - H5, 1e-6) # Debi guncelleme
    
    delta_q = H1 - h_buh_c
    h_buh_as_g = h_buh_g - delta_q
    qbuh = h_buh_c - h_yog_c
    
    cp = CP.PropsSI('C', 'P', P_buh_c * 1000.0, 'Q', 1, SoA)
    cv = CP.PropsSI('O', 'P', P_buh_c * 1000.0, 'Q', 1, SoA)
    k_val = cp / cv
    
    # Kompresör Method
    w_komp = 0
    w_komp_p = 0
    h_komp_c = 0
    
    if xx == 1:
        if custom_n is not None and custom_n > 0:
            k_val = custom_n
        v = 1.0 / CP.PropsSI('D', 'P', P_ak * 1000.0, 'Q', 1, SoA)
        v_p = 1.0 / safe_D_PT(P_so * 1000.0, T1_K, SoA)
        w_komp = -((k_val/(k_val-1))*P_ak*v*(1-(P_yog/P_buh_c)**((k_val-1)/k_val))) / eta_komp
        w_komp_p = -((k_val/(k_val-1))*P_so*v_p*(1-(P_yog/P_so)**((k_val-1)/k_val))) / eta_komp
        h_komp_c = H1 + (w_komp)
        h_komp_c_p = H1 + (w_komp_p)

    elif xx == 2:
        hkomp_c = CP.PropsSI('H', 'S', s_ak * 1000.0, 'P', P_yog * 1000.0, SoA) / 1000.0
        hkomp_c_p = CP.PropsSI('H', 'S', S1 * 1000.0, 'P', P_yog * 1000.0, SoA) / 1000.0
        w_komp = (hkomp_c - h_ak) / eta_komp
        w_komp_p = (hkomp_c_p - H1) / eta_komp
        h_komp_c = H1 + (w_komp)
        h_komp_c_p = H1 + (w_komp_p)

    elif xx == 3: # Nelson James 2016
        hkomp_c = CP.PropsSI('H', 'S', s_ak * 1000.0, 'P', P_yog * 1000.0, SoA) / 1000.0
        T_komp_c = CP.PropsSI('T', 'P', P_yog * 1000.0, 'H', hkomp_c * 1000.0, SoA) - 273.15
        hkomp_c_p = CP.PropsSI('H', 'S', S1 * 1000.0, 'P', P_yog * 1000.0, SoA) / 1000.0
        T_komp_c_p = CP.PropsSI('T', 'P', P_yog * 1000.0, 'H', hkomp_c_p * 1000.0, SoA) - 273.15
        ws = (hkomp_c - h10) / eta_komp
        ws_p = (hkomp_c_p - H1) / eta_komp
        waci = 50.0
        tork = 0.65
        wf = 2.0 * math.pi * tork * waci
        v1 = 1.0 / safe_D_PT(P_si * 1000.0, T_komp_c + 273.15, SoA)
        v2 = 1.0 / safe_D_PT(P_ak * 1000.0, T_komp_c + 273.15, SoA)
        v1p = 1.0 / safe_D_PT(P_si * 1000.0, T_komp_c_p + 273.15, SoA)
        v2p = 1.0 / safe_D_PT(P_so * 1000.0, T_komp_c_p + 273.15, SoA)       
        Pint = math.sqrt(P_si * P_ak)
        Pintp = math.sqrt(P_si * P_so)
        wv = math.sqrt(v1 * v2) * (P_si - Pint)
        wvp = math.sqrt(v1p * v2p) * (P_si - Pintp)     
        w_komp = wf / mdot / 1000.0 + wv + ws
        w_komp_p = wf / mdot / 1000.0 + wvp + ws_p
        h_komp_c = H1 + (w_komp)
        h_komp_c_p = H1 + (w_komp_p)

    elif xx == 4: # CK LEE 2013
        v = 1.0 / CP.PropsSI('D', 'P', P_ak * 1000.0, 'Q', 1, SoA)
        v_p = 1.0 / safe_D_PT(P_so * 1000.0, T1_K, SoA)
        w_komp = ((k_val/(k_val-1))*P_ak*v*(1-(P_yog/P_ak)**((k_val-1)/k_val))) / eta_komp
        w_komp_p = ((k_val/(k_val-1))*P_so*v_p*(1-(P_yog/P_so)**((k_val-1)/k_val))) / eta_komp
        hk = h10 + abs(w_komp)
        hk_p = H1 + abs(w_komp_p)
        Tk = CP.PropsSI('T', 'P', P_yog * 1000.0, 'H', hk * 1000.0, SoA) - 273.15
        Tk_p = CP.PropsSI('T', 'P', P_yog * 1000.0, 'H', hk_p * 1000.0, SoA) - 273.15
        Skc = CP.PropsSI('S', 'P', P_si * 1000.0, 'T', Tk + 273.15, SoA) / 1000.0
        Skc_p = CP.PropsSI('S', 'P', P_si * 1000.0, 'T', Tk_p + 273.15, SoA) / 1000.0
        hkomp_c = hk    
        hkomp_c_p = hk_p
        # Corrected logarithm inputs to Kelvin to prevent math domain error at negative temperatures
        T_yog_K = T_yog + 273.15
        Tak_K_val = Tak + 273.15
        T1_K_val = T1 + 273.15
        w_komp = ((hkomp_c - h10) * 1000.0 - (Skc - s_ak) * 1000.0 * (T_yog_K - Tak_K_val) / math.log(T_yog_K / Tak_K_val)) / 1000.0
        w_komp_p = ((hkomp_c_p - H1) * 1000.0 - (Skc_p - S1) * 1000.0 * (T_yog_K - T1_K_val) / math.log(T_yog_K / T1_K_val)) / 1000.0
        h_komp_c = H1 + (w_komp)
        h_komp_c_p = H1 + (w_komp_p)
    elif xx == 5: # Ramaraj 2014
        rhooil = 981.0
        hkomp_c = CP.PropsSI('H', 'S', s_ak * 1000.0, 'P', P_yog * 1000.0, SoA) / 1000.0
        hkomp_c_p = CP.PropsSI('H', 'S', S1 * 1000.0, 'P', P_yog * 1000.0, SoA) / 1000.0
        D_ak = CP.PropsSI('D', 'H', h_ak * 1000.0, 'P', P_ak * 1000.0, SoA)
        D_ak_p = CP.PropsSI('D', 'H', H1 * 1000.0, 'P', P_so * 1000.0, SoA)
        D_kc = CP.PropsSI('D', 'H', hkomp_c * 1000.0, 'P', P_yog * 1000.0, SoA)
        D_kc_p = CP.PropsSI('D', 'H', hkomp_c_p * 1000.0, 'P', P_yog * 1000.0, SoA)        
        rho1m = (rhooil * D_ak) / (0.9 * rhooil + 0.1 * D_ak)
        rho1m_p = (rhooil * D_ak_p) / (0.9 * rhooil + 0.1 * D_ak_p)
        rho2m = (rhooil * D_kc) / (0.9 * rhooil + 0.1 * D_kc)
        rho2m_p = (rhooil * D_kc_p) / (0.9 * rhooil + 0.1 * D_kc_p)
        n = math.log(P_yog / P_ak) / math.log(rho2m / rho1m)
        n_p = math.log(P_yog / P_so) / math.log(rho2m_p / rho1m_p)
        C17=42.29; C18=-8.066; C19=23.45; C20=28.71; C21=3352.0
        w_komp = ((n/((n-1)*D_ak))*(C17+C18*0.1+C19*0.1*0.1)*(C20*P_ak+C21) * ((P_yog/P_ak)**((n-1)/n)-1)/1000.0) / eta_komp
        w_komp_p = ((n_p/((n_p-1)*D_ak_p))*(C17+C18*0.1+C19*0.1*0.1)*(C20*P_so+C21) * ((P_yog/P_so)**((n_p-1)/n_p)-1)/1000.0) / eta_komp
        h_komp_c = H1 + (w_komp)
        h_komp_c_p = H1 + (w_komp_p)
    elif xx == 6: # Elgendy 2011
        hkomp_c = CP.PropsSI('H', 'S', s_ak * 1000.0, 'P', P_yog * 1000.0, SoA) / 1000.0
        T_komp_c = CP.PropsSI('T', 'P', P_yog * 1000.0, 'H', hkomp_c * 1000.0, SoA) - 273.15
        hkomp_c_p = CP.PropsSI('H', 'S', S1 * 1000.0, 'P', P_yog * 1000.0, SoA) / 1000.0
        T_komp_c_p = CP.PropsSI('T', 'P', P_yog * 1000.0, 'H', hkomp_c_p * 1000.0, SoA) - 273.15
        a=-1.207E-4; b=3.277E-4; c=-9.715E-5; d=5.256E-4; e=-1.416
        Y = math.exp(a*1450 + b*P_so + c*P_si + d*(T10) + e)
        Y_p = math.exp(a*1450 + b*P_so + c*P_si + d*(T1) + e)
        ver = Y * (P_si / P_ak) + 0.02
        ver_p = Y_p * (P_si / P_so) + 0.02
        w_komp = (hkomp_c - h10)/ver + (1.0/safe_D_PT(P_si * 1000.0, T_komp_c + 273.15, SoA)) * (math.sqrt(P_si*P_ak)-P_ak)
        w_komp_p = (hkomp_c_p - H1)/ver_p + (1.0/safe_D_PT(P_si * 1000.0, T_komp_c_p + 273.15, SoA)) * (math.sqrt(P_si*P_so)-P_so)
        h_komp_c = H1 + (w_komp)
        h_komp_c_p = H1 + (w_komp_p)
    elif xx == 7: # ŞİŞMAN et.al
        rhooil = 981.0
        D_ak=CP.PropsSI('D','H',h_ak*1000.0,'P',P_ak*1000.0,SoA)
        D_ak_p=CP.PropsSI('D','H',H1*1000.0,'P',P_so*1000.0,SoA)
        hkomp_c_p=CP.PropsSI('H','S',S1*1000.0,'P',P_yog*1000.0,SoA)/1000.0
        T_komp_c_p=CP.PropsSI('T','P',P_yog*1000.0,'H',hkomp_c_p*1000.0,SoA)-273.15
        # Corrected s_buh to s_ak for isentropic enthalpy of standard cycle
        hkomp_c=CP.PropsSI('H','S',s_ak*1000.0,'P',P_yog*1000.0,SoA)/1000.0
        T_komp_c=CP.PropsSI('T','P',P_yog*1000.0,'H',hkomp_c*1000.0,SoA)-273.15
        D_kc_p=CP.PropsSI('D','H',hkomp_c_p*1000.0,'P',P_yog*1000.0,SoA)
        D_kc=CP.PropsSI('D','H',hkomp_c*1000.0,'P',P_yog*1000.0,SoA)
        rho1m=(rhooil*D_ak)/(0.9*rhooil+0.1*D_ak)
        rho1m_p=(rhooil*D_ak_p)/(0.9*rhooil+0.1*D_ak_p)
        rho2m=(rhooil*D_kc)/(0.9*rhooil+0.1*D_kc)
        rho2m_p=(rhooil*D_kc_p)/(0.9*rhooil+0.1*D_kc_p)
        n=math.log(P_yog/P_ak)/math.log(rho2m/rho1m)
        n_p=math.log(P_yog/P_so)/math.log(rho2m_p/rho1m_p)
        Pint=math.sqrt(P_si*P_ak)
        Pint_p=math.sqrt(P_si*P_so)
        v1=(1.0/safe_D_PT(P_si*1000.0, T_komp_c+273.15, SoA))
        v2=(1.0/safe_D_PT(P_ak*1000.0, T_komp_c+273.15, SoA))
        v1p=(1.0/safe_D_PT(P_si*1000.0, T_komp_c_p+273.15, SoA))
        v2p=(1.0/safe_D_PT(P_so*1000.0, T_komp_c_p+273.15, SoA))
        v_int=math.sqrt(v1*v2)
        v_int_p=math.sqrt(v1p*v2p)
        waci=50.0
        tork=0.65
        wf=2.0*math.pi*tork*waci
        w_komp=(v_int*(P_si-Pint)/2.0+((n/((n-1)*rho1m))*(42.0-8.0*0.1+23.0*0.1*0.1)*(14.0*P_ak+1676) * ((P_yog/P_ak)**((n-1)/n)-1)/1000.0)+eta_komp*math.pi*tork*waci/mdot/1000.0+0.5*(hkomp_c-h10))/eta_komp
        w_komp_p=(v_int_p*(P_si-Pint_p)/2.0+((n_p/((n_p-1)*rho1m_p))*(42.0-8.0*0.1+23.0*0.1*0.1)*(14.0*P_so+1676) * ((P_yog/P_so)**((n_p-1)/n_p)-1)/1000.0)+eta_komp*math.pi*tork*waci/mdot/1000.0+0.5*(hkomp_c_p-H1))/eta_komp
        h_komp_c = H1 + (w_komp)
        h_komp_c_p = H1 + (w_komp_p)


    T_komp_c = CP.PropsSI('T', 'P', P_yog * 1000.0, 'H', h_komp_c_p * 1000.0, SoA) - 273.15
    Q_yog_deneme = mdot * (h_komp_c_p - h_yog_c)
    
    h_kv = H5
    qbuh=h10-h_kv
    delta_l=h_kv-h_yog_c
    EER = qbuh / max(abs(w_komp), 1e-6)
    EER_p = (qbuh) / max(abs(w_komp_p), 1e-6)
    
    # Calculate additional entropies for the table points
    try:
        s_komp = CP.PropsSI('S', 'P', P_yog * 1000.0, 'H', h_komp_c_p * 1000.0, SoA) / 1000.0
    except:
        s_komp = S1
        
    try:
        s_kv = CP.PropsSI('S', 'P', P_buh_c * 1000.0, 'H', h_kv * 1000.0, SoA) / 1000.0
    except:
        s_kv = s_buh_c
        
    # Compile thermodynamic points
    points = []
    
    # Point 1: Evaporator sat. vapor outlet
    points.append({
        'label': '1',
        'desc_tr': 'Buharlaştırıcı Çıkışı',
        'desc_en': 'Evaporator Outlet',
        'T': T_buh,
        'P': P_buh_c,
        'h': h_buh_c,
        's': s_buh_c,
        'active': True
    })
    
    # Point 1': Evaporator superheating outlet
    points.append({
        'label': "1'",
        'desc_tr': 'Aşırı Kızdırma Çıkışı',
        'desc_en': 'Evaporator Superheat Outlet',
        'T': Tak,
        'P': P_buh_c,
        'h': h_ak,
        's': s_ak,
        'active': dT_ak > 0.01
    })
    
    # Point 1'': IHX vapor outlet
    points.append({
        'label': "1''",
        'desc_tr': 'IHX Buhar Çıkışı',
        'desc_en': 'IHX Vapor Outlet',
        'T': T1,
        'P': P_so,
        'h': H1,
        's': S1,
        'active': ihx_enabled
    })
    
    # Point 2: Compressor outlet
    points.append({
        'label': '2',
        'desc_tr': 'Kompresör Çıkışı',
        'desc_en': 'Compressor Outlet',
        'T': T_komp_c,
        'P': P_yog,
        'h': h_komp_c_p,
        's': s_komp,
        'active': True
    })
    
    # Point 3: Condenser sat. liquid outlet
    T3_val = T_bubble_yog_K - 273.15
    points.append({
        'label': '3',
        'desc_tr': 'Yoğuşturucu Çıkışı',
        'desc_en': 'Condenser Outlet',
        'T': T3_val,
        'P': P_yog,
        'h': h_yog_c,
        's': s_yog_c,
        'active': True
    })
    
    # Point 3': Subcooling outlet
    points.append({
        'label': "3'",
        'desc_tr': 'Aşırı Soğutma Çıkışı',
        'desc_en': 'Condenser Subcooling Outlet',
        'T': T_as,
        'P': P_yog,
        'h': H_as,
        's': S_as,
        'active': dT_as > 0.01
    })
    
    # Point 3'': IHX liquid outlet
    points.append({
        'label': "3''",
        'desc_tr': 'IHX Sıvı Çıkışı',
        'desc_en': 'IHX Liquid Outlet',
        'T': T5,
        'P': P_yog,
        'h': H5,
        's': S5,
        'active': ihx_enabled
    })
    
    # Point 4: Evaporator inlet
    points.append({
        'label': '4',
        'desc_tr': 'Buharlaştırıcı Girişi',
        'desc_en': 'Evaporator Inlet',
        'T': T_buh,
        'P': P_buh_c,
        'h': h_kv,
        's': s_kv,
        'active': True
    })

    res = {
        'EER': EER,
        'EER_p': EER_p,
        'W_comp_p': w_komp_p,
        'w_komp': w_komp,
        'Q_buh': qbuh,
        'mdot': mdot,
        'P_buh_c': P_buh_c,
        'P_yog': P_yog,
        'P_evap': P_buh_c,
        'P_cond': P_yog,
        'h_kv': h_kv,
        'h_buh_g': h_buh_g,
        'h_buh_c': h_buh_c,
        'h_ak': h_ak,
        'h_komp_c': h_komp_c_p, # Use actual compressor discharge enthalpy h_komp_c_p
        'h_yog_c': h_yog_c,
        'T1': T1,
        'T2': T_komp_c,
        'T3': T_yog,
        'T4': T4,
        'T5': T5,
        'T6': T_buh,
        'S1': S1,
        'H1': H1,
        's_yog_c': s_yog_c,
        'points': points
    }
    return res

