import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import CoolProp.CoolProp as CP
import numpy as np
import stim_math

# Suppress Matplotlib warnings
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

def get_resource_paths(filename):
    paths = [
        filename, 
        os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    ]
    if getattr(sys, 'frozen', False):
        paths.append(os.path.join(sys._MEIPASS, filename))
        paths.append(os.path.join(os.path.dirname(sys.executable), filename))
        paths.append(os.path.join(os.path.dirname(os.path.dirname(sys.executable)), filename))
    return paths

class STIMApp:
    def __init__(self, root):
        self.root = root
        self.current_lang = 'tr'  # Default language
        self.input_font_size = 11 # Default base font size for inputs
        self.last_res = None
        self.last_inputs = None
        
        self.i18n = {
            'tr': {
                'title': "STMT - Soğutma Tesisatı Modelleme ve Tasarım",
                'sub1': "Soğutma Tesisatı Modelleme ve Tasarım",
                'sub2': "Cooling Installation Modeling and Design",
                'about_btn': "Hakkında",
                'inputs_title': "Verilenler:",
                'ref_label': "Soğutucu Akışkan (SoA):",
                'q_buh': "Soğutma Yükü q_buh [kW]:",
                't_buh': "Buharlaşma Sıcaklığı T_buh [°C]:",
                't_yog': "Yoğuşma Sıcaklığı T_yog [°C]:",
                'dt_ak': "Aşırı Kızdırma dT_ak [°C]:",
                'dt_as': "Aşırı Soğutma dT_as [°C]:",
                'ihx_label': "İç Isı Değiştirici (IHX):",
                'ihx_options': ["yok", "var"],
                'ihx_sizing': "IHX Boyutlandırma",
                'dt_as_ihx': "IHX Aşırı Soğutma dT_as_IHX [°C]:",
                'd_ic': "İç Çap D_ic [m]:",
                'd_dis': "Dış Çap D_dis [m]:",
                'kb': "Isıl İletkenlik kb [W/(mK)]:",
                'eta': "Komp. İzentropik Verim eta_komp:",
                'hl': "Isı Kaybı Oranı h_l:",
                'n_poly': "Politropik Üs (Opsiyonel) n:",
                'comp_label': "Kompresör Modeli:",
                'calc_btn': "Çözümle ve Çiz",
                'ph_tab': "P-h Diyagramı",
                'ts_tab': "T-s Diyagramı",
                'diagrams_tab': "P-h ve T-s Diyagramları",
                'table_tab': "Tablo",
                'cycle_type_lbl': "Çevrim Tipi:",
                'cycle_type_options': ["Tek Kademeli", "Kaskad"],
                'soa_high_lbl': "SoA Yüksek (A):",
                'soa_low_lbl': "SoA Alçak (B):",
                't_ara_lbl': "Ara Yoğuşma Sıcaklığı T_ara [°C]:",
                'dt_hx_lbl': "Kaskad Sıcaklık Farkı dT_hx [°C]:",
                'ihx_A_lbl': "Yüksek Çevrim IHX dT_IHX,A [°C] (0 = yok):",
                'ihx_B_lbl': "Alçak Çevrim IHX dT_IHX,B [°C] (0 = yok):",
                'dt_ak_A_lbl': "Yüksek Çevrim Aşırı Kızdırma dT_ak_A [°C]:",
                'dt_as_A_lbl': "Yüksek Çevrim Aşırı Soğutma dT_as_A [°C]:",
                'dt_ak_B_lbl': "Alçak Çevrim Aşırı Kızdırma dT_ak_B [°C]:",
                'dt_as_B_lbl': "Alçak Çevrim Aşırı Soğutma dT_as_B [°C]:",
                'eta_A_lbl': "Yüksek Kompresör Verimi eta_A:",
                'eta_B_lbl': "Alçak Kompresör Verimi eta_B:",
                'comp_A_lbl': "Yüksek Kompresör Modeli (A):",
                'comp_B_lbl': "Alçak Kompresör Modeli (B):",
                'comp_models': [
                    "1 - Politropik İş Denklemi", "2 - Adiyabatik kompresör için Birinci Yasa", 
                    "3 - Nelson-James modeli (2016)", "4 - CK Lee modeli (2013)", 
                    "5 - Ramaraj modeli (2014)", "6 - Elgendy modeli (2011)", "7 - Sisman modeli (2023)"
                ],
                'res_header': "--- TERMODİNAMİK SONUÇLAR ---\n",
                'font_size_lbl': "Yazı Boyutu / Font:",
                'report_btn': "Rapor Al",
                'about_title': "STMT Hakkında",
                'about_text': (
                    "Sürüm: 1.1\n\n"
                    "Bu yazılım soğutma çevrimi analizleri ve diyagramlarının\n"
                    "oluşturulmasını sağlamak amacıyla geliştirilmiştir.\n\n\n"
                    "Bu program Prof. Dr. İsmail Cem Parmaksızoğlu'nun danışmanlığında\n"
                    "Süleyman ŞİŞMAN tarafından yazılan doktora tezi kapsamında geliştirilmiştir.\n\n"
                    "Şişman, S. (2025). Metal köpük iç ısı değiştiricili R404A soğutma çevriminin ısıl modellenmesi\n"
                    "ve deneysel olarak incelenmesi [Doktora tezi, İstanbul Teknik Üniversitesi].\n"
                    "YÖK Ulusal Tez Merkezi. (Tez No. 930379)\n"
                    "http://hdl.handle.net/11527/26983\n"
                ),
                'help_btn': "Yardım"
            },
            'en': {
                'title': "STMT - Cooling Installation Modeling and Design",
                'sub1': "Cooling Installation Modeling and Design",
                'sub2': "Soğutma Tesisatı Modelleme ve Tasarım",
                'about_btn': "About",
                'inputs_title': "Input Parameters",
                'ref_label': "Refrigerant (SoA):",
                'q_buh': "Cooling Load q_buh [kW]:",
                't_buh': "Evap. Temperature T_buh [°C]:",
                't_yog': "Cond. Temperature T_yog [°C]:",
                'dt_ak': "Superheating dT_ak [°C]:",
                'dt_as': "Subcooling dT_as [°C]:",
                'ihx_label': "Internal Heat Exchanger (IHX):",
                'ihx_options': ["no", "yes"],
                'ihx_sizing': "IHX Sizing",
                'dt_as_ihx': "IHX Subcooling dT_as_IHX [°C]:",
                'd_ic': "Inner Diameter D_ic [m]:",
                'd_dis': "Outer Diameter D_dis [m]:",
                'kb': "Thermal Conductivity kb [W/(mK)]:",
                'eta': "Comp. Isentropic Eff. eta_komp:",
                'hl': "Heat Loss Ratio h_l:",
                'n_poly': "Polytropic Exp. (Optional) n:",
                'comp_label': "Compressor Model:",
                'calc_btn': "Solve & Plot",
                'ph_tab': "P-h Diagram",
                'ts_tab': "T-s Diagram",
                'diagrams_tab': "P-h and T-s Diagrams",
                'table_tab': "Table",
                'cycle_type_lbl': "Cycle Type:",
                'cycle_type_options': ["Single Stage", "Cascade"],
                'soa_high_lbl': "SoA High (A):",
                'soa_low_lbl': "SoA Low (B):",
                't_ara_lbl': "Inter. Cond. Temp. T_ara [°C]:",
                'dt_hx_lbl': "Cascade Temp. Diff. dT_hx [°C]:",
                'ihx_A_lbl': "High Cycle IHX dT_IHX,A [°C] (0 = none):",
                'ihx_B_lbl': "Low Cycle IHX dT_IHX,B [°C] (0 = none):",
                'dt_ak_A_lbl': "High Cycle Superheat dT_ak_A [°C]:",
                'dt_as_A_lbl': "High Cycle Subcool dT_as_A [°C]:",
                'dt_ak_B_lbl': "Low Cycle Superheat dT_ak_B [°C]:",
                'dt_as_B_lbl': "Low Cycle Subcool dT_as_B [°C]:",
                'eta_A_lbl': "High Comp. Efficiency eta_A:",
                'eta_B_lbl': "Low Comp. Efficiency eta_B:",
                'comp_A_lbl': "High Compressor Model (A):",
                'comp_B_lbl': "Low Compressor Model (B):",
                'comp_models': [
                    "1 - Polytropic Work Equation", "2 - First Law for Adiabatic Compressor","3 - Nelson-James model (2016)", "4 - CK Lee model (2013)","5 - Ramaraj model (2014)", "6 - Elgendy model (2011)", "7 - Sisman model (2023)"
                ],
                'res_header': "--- THERMODYNAMIC RESULTS ---\n",
                'font_size_lbl': "Font Size / Yazı:",
                'report_btn': "Generate Report",
                'about_title': "About STMT",
                'about_text': (
                    "Version: 1.1\n\n"
                    "This software was developed for the analysis of refrigeration cycles\n"
                    "and the generation of thermodynamic diagrams.\n\n\n"
                    "This program was developed within the scope of the doctoral thesis written by\n"
                    "Süleyman ŞİŞMAN under the supervision of Prof. Dr. İsmail Cem Parmaksızoğlu.\n\n"
                    "Şişman, S. (2025). Thermal modeling and experimental investigation of an R404A refrigeration cycle\n"
                    "with metal foam heat exchanger [Doctoral dissertation, Istanbul Technical University].\n"
                    "Council of Higher Education Thesis Center. (Thesis No. 930379)\n"
                    "http://hdl.handle.net/11527/26983\n"
                ),
                'help_btn': "Help"
            }
        }
        
        self.root.title(self.i18n[self.current_lang]['title'])
        self.root.geometry("1400x1000")
        
        # Styles
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', font=('Segoe UI', 11))
        style.configure('TButton', font=('Segoe UI', 11, 'bold'))
        
        self.create_widgets()
        
    def create_widgets(self):
        # Top Header Frame
        header_frame = ttk.Frame(self.root, padding="5")
        header_frame.pack(side=tk.TOP, fill=tk.X)
        
        # Left Logo
        logo_frame = ttk.Frame(header_frame)
        logo_frame.pack(side=tk.LEFT, anchor='w')
        
        try:
            from PIL import Image, ImageTk
            import os
            img_path = None
            for p in ["logo.png", "logo.jpg", "STIM_logo.jpg", "STIM_logo.png", "icon.ico"]:
                for rp in get_resource_paths(p):
                    if os.path.exists(rp):
                        img_path = rp
                        break
                if img_path:
                    break
            if img_path:
                img = Image.open(img_path)
                img = img.resize((217, 120), Image.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                logo_lbl = ttk.Label(logo_frame, image=self.logo_img)
                logo_lbl.pack()
        except Exception as e:
            pass
            
        # Language Toggle Frame (Centered)
        lang_frame = ttk.Frame(header_frame)
        lang_frame.pack(side=tk.TOP, anchor='n', pady=5)
        
        self.btn_tr = ttk.Button(lang_frame, text="Türkçe", width=10, command=lambda: self.switch_language('tr'))
        self.btn_tr.pack(side=tk.LEFT, padx=5)
        
        self.btn_en = ttk.Button(lang_frame, text="English", width=10, command=lambda: self.switch_language('en'))
        self.btn_en.pack(side=tk.LEFT, padx=5)

        # Right Titles
        self.title_frame = ttk.Frame(header_frame)
        self.title_frame.pack(side=tk.RIGHT, anchor='e', padx=20)
        
        self.title_lbl = ttk.Label(self.title_frame, text="STMT", font=('Segoe UI', 24, 'bold'), foreground="#2c3e50")
        self.title_lbl.pack(side=tk.TOP, anchor='e')
        self.sub_lbl1 = ttk.Label(self.title_frame, text=self.i18n[self.current_lang]['sub1'], font=('Segoe UI', 12, 'italic'), foreground="#34495e")
        self.sub_lbl1.pack(side=tk.TOP, anchor='e')
        self.sub_lbl2 = ttk.Label(self.title_frame, text=self.i18n[self.current_lang]['sub2'], font=('Segoe UI', 10), foreground="#7f8c8d")
        self.sub_lbl2.pack(side=tk.TOP, anchor='e')
        
        # Bottom Frame
        bottom_frame = ttk.Frame(self.root, padding="5")
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.report_btn = ttk.Button(bottom_frame, text=self.i18n[self.current_lang].get('report_btn', 'Rapor Al'), width=15, command=self.generate_report)
        self.report_btn.pack(side=tk.LEFT, padx=10, pady=2)
        
        self.about_lbl = ttk.Button(bottom_frame, text=self.i18n[self.current_lang]['about_btn'], width=15, command=self.show_about)
        self.about_lbl.pack(side=tk.RIGHT, padx=10, pady=2)
        
        self.help_lbl = ttk.Button(bottom_frame, text=self.i18n[self.current_lang]['help_btn'], width=15, command=self.show_help)
        self.help_lbl.pack(side=tk.RIGHT, padx=10, pady=2)
        
        # Main Content Frame
        content_frame = ttk.Frame(self.root, padding="8")
        content_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # Left Panel - Inputs
        self.input_frame = ttk.LabelFrame(content_frame, text=self.i18n[self.current_lang]['inputs_title'], padding="5")
        self.input_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))

        # Variables
        self.vars = {
            'SoA': tk.StringVar(value="R404A"),
            'Q_buh': tk.DoubleVar(value=1.0),
            'T_buh': tk.DoubleVar(value=5.0),
            'T_yog': tk.DoubleVar(value=35.0),
            'dT_ak': tk.DoubleVar(value=0.0001),
            'dT_as': tk.DoubleVar(value=0.0001),
            'dT_as_IHX': tk.DoubleVar(value=0.0001),
            'D_ic': tk.DoubleVar(value=0.016),
            'D_dis': tk.DoubleVar(value=0.028),
            'kb': tk.DoubleVar(value=400.0),
            'eta_komp': tk.DoubleVar(value=0.85),
            'h_l': tk.DoubleVar(value=0.6),
            'n_poly': tk.StringVar(value=""),
            'comp_model': tk.StringVar(value=self.i18n[self.current_lang]['comp_models'][6]),
            'IHX_var_yok': tk.StringVar(value="yok"),
            'IHX_boyutlandirma': tk.BooleanVar(value=False),
            
            # Cascade variables
            'cycle_type': tk.StringVar(value="Tek Kademeli"),
            'SoA_A': tk.StringVar(value="R134a"),
            'SoA_B': tk.StringVar(value="R134a"),
            'T_ara_yog': tk.DoubleVar(value=0.0),
            'dT_hx': tk.DoubleVar(value=5.0),
            'dT_ak_A': tk.DoubleVar(value=0.0001),
            'dT_as_A': tk.DoubleVar(value=0.0001),
            'dT_ak_B': tk.DoubleVar(value=0.0001),
            'dT_as_B': tk.DoubleVar(value=0.0001),
            'eta_komp_A': tk.DoubleVar(value=0.85),
            'eta_komp_B': tk.DoubleVar(value=0.85),
            'dT_as_IHX_A': tk.DoubleVar(value=0.0),
            'dT_as_IHX_B': tk.DoubleVar(value=0.0),
            'comp_model_A': tk.StringVar(value=self.i18n[self.current_lang]['comp_models'][1]),
            'comp_model_B': tk.StringVar(value=self.i18n[self.current_lang]['comp_models'][1])
        }

        # Construct ALL Coolprop Fluids list
        all_fluids = CP.get_global_param_string('FluidsList').split(',')
        r_fluids = sorted([f for f in all_fluids if f.startswith('R')])
        non_r_fluids = sorted([f for f in all_fluids if not f.startswith('R')])
        fluid_list = r_fluids + non_r_fluids

        # Label list for translation updating
        self.input_labels = []
        
        # 1. Always visible widgets
        self.lbl_cycle_type = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['cycle_type_lbl'])
        self.cycle_type_combo = ttk.Combobox(self.input_frame, textvariable=self.vars['cycle_type'], values=self.i18n[self.current_lang]['cycle_type_options'], state="readonly", width=15)
        self.cycle_type_combo.bind("<<ComboboxSelected>>", lambda e: self.toggle_ihx_visibility())
        
        self.lbl_qbuh = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['q_buh'])
        self.ent_qbuh = ttk.Entry(self.input_frame, textvariable=self.vars['Q_buh'], width=18)
        self.input_labels.append((self.lbl_qbuh, 'q_buh'))
        
        self.lbl_tbuh = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['t_buh'])
        self.ent_tbuh = ttk.Entry(self.input_frame, textvariable=self.vars['T_buh'], width=18)
        self.input_labels.append((self.lbl_tbuh, 't_buh'))
        
        self.lbl_tyog = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['t_yog'])
        self.ent_tyog = ttk.Entry(self.input_frame, textvariable=self.vars['T_yog'], width=18)
        self.input_labels.append((self.lbl_tyog, 't_yog'))

        # 2. Single-Stage widgets
        self.lbl_ref = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['ref_label'])
        self.ref_combo = ttk.Combobox(self.input_frame, textvariable=self.vars['SoA'], values=fluid_list, state="readonly", width=15)
        
        self.lbl_dt_ak = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['dt_ak'])
        self.ent_dt_ak = ttk.Entry(self.input_frame, textvariable=self.vars['dT_ak'], width=18)
        self.lbl_dt_as = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['dt_as'])
        self.ent_dt_as = ttk.Entry(self.input_frame, textvariable=self.vars['dT_as'], width=18)
        self.lbl_eta = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['eta'])
        self.ent_eta = ttk.Entry(self.input_frame, textvariable=self.vars['eta_komp'], width=18)
        self.lbl_n_poly = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['n_poly'])
        self.ent_n_poly = ttk.Entry(self.input_frame, textvariable=self.vars['n_poly'], width=18)
        
        self.input_labels.extend([
            (self.lbl_dt_ak, 'dt_ak'),
            (self.lbl_dt_as, 'dt_as'),
            (self.lbl_eta, 'eta'),
            (self.lbl_n_poly, 'n_poly')
        ])
        self.single_stage_inputs = [
            (self.lbl_dt_ak, self.ent_dt_ak),
            (self.lbl_dt_as, self.ent_dt_as),
            (self.lbl_eta, self.ent_eta),
            (self.lbl_n_poly, self.ent_n_poly)
        ]

        self.lbl_comp = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['comp_label'])
        self.comp_combo = ttk.Combobox(self.input_frame, textvariable=self.vars['comp_model'], values=self.i18n[self.current_lang]['comp_models'], state="readonly", width=25)

        self.lbl_ihx = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['ihx_label'])
        self.ihx_combo = ttk.Combobox(self.input_frame, textvariable=self.vars['IHX_var_yok'], values=self.i18n[self.current_lang]['ihx_options'], state="readonly", width=15)
        self.ihx_combo.bind("<<ComboboxSelected>>", lambda e: self.toggle_ihx_visibility())

        self.lbl_dt_as_ihx = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['dt_as_ihx'])
        self.ent_dt_as_ihx = ttk.Entry(self.input_frame, textvariable=self.vars['dT_as_IHX'], width=18)
        self.lbl_hl = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['hl'])
        self.ent_hl = ttk.Entry(self.input_frame, textvariable=self.vars['h_l'], width=18)
        
        self.input_labels.extend([
            (self.lbl_dt_as_ihx, 'dt_as_ihx'),
            (self.lbl_hl, 'hl')
        ])
        self.ihx_widgets = [self.lbl_dt_as_ihx, self.ent_dt_as_ihx, self.lbl_hl, self.ent_hl]
        
        self.ihx_toggle_cb = ttk.Checkbutton(self.input_frame, text=self.i18n[self.current_lang]['ihx_sizing'], variable=self.vars['IHX_boyutlandirma'], command=self.toggle_ihx_visibility)

        self.lbl_d_ic = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['d_ic'])
        self.ent_d_ic = ttk.Entry(self.input_frame, textvariable=self.vars['D_ic'], width=18)
        self.lbl_d_dis = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['d_dis'])
        self.ent_d_dis = ttk.Entry(self.input_frame, textvariable=self.vars['D_dis'], width=18)
        self.lbl_kb = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['kb'])
        self.ent_kb = ttk.Entry(self.input_frame, textvariable=self.vars['kb'], width=18)
        
        self.input_labels.extend([
            (self.lbl_d_ic, 'd_ic'),
            (self.lbl_d_dis, 'd_dis'),
            (self.lbl_kb, 'kb')
        ])
        self.ihx_sizing_widgets = [self.lbl_d_ic, self.ent_d_ic, self.lbl_d_dis, self.ent_d_dis, self.lbl_kb, self.ent_kb]

        # 3. Cascade widgets
        self.lbl_ref_A = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['soa_high_lbl'])
        self.ref_combo_A = ttk.Combobox(self.input_frame, textvariable=self.vars['SoA_A'], values=fluid_list, state="readonly", width=15)
        self.lbl_ref_B = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['soa_low_lbl'])
        self.ref_combo_B = ttk.Combobox(self.input_frame, textvariable=self.vars['SoA_B'], values=fluid_list, state="readonly", width=15)
        
        self.lbl_t_ara = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['t_ara_lbl'])
        self.ent_t_ara = ttk.Entry(self.input_frame, textvariable=self.vars['T_ara_yog'], width=18)
        self.lbl_dt_hx = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['dt_hx_lbl'])
        self.ent_dt_hx = ttk.Entry(self.input_frame, textvariable=self.vars['dT_hx'], width=18)
        self.lbl_dt_ak_A = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['dt_ak_A_lbl'])
        self.ent_dt_ak_A = ttk.Entry(self.input_frame, textvariable=self.vars['dT_ak_A'], width=18)
        self.lbl_dt_as_A = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['dt_as_A_lbl'])
        self.ent_dt_as_A = ttk.Entry(self.input_frame, textvariable=self.vars['dT_as_A'], width=18)
        self.lbl_dt_ak_B = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['dt_ak_B_lbl'])
        self.ent_dt_ak_B = ttk.Entry(self.input_frame, textvariable=self.vars['dT_ak_B'], width=18)
        self.lbl_dt_as_B = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['dt_as_B_lbl'])
        self.ent_dt_as_B = ttk.Entry(self.input_frame, textvariable=self.vars['dT_as_B'], width=18)
        self.lbl_eta_A = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['eta_A_lbl'])
        self.ent_eta_A = ttk.Entry(self.input_frame, textvariable=self.vars['eta_komp_A'], width=18)
        self.lbl_eta_B = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['eta_B_lbl'])
        self.ent_eta_B = ttk.Entry(self.input_frame, textvariable=self.vars['eta_komp_B'], width=18)
        
        self.lbl_ihx_A = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['ihx_A_lbl'])
        self.ent_ihx_A = ttk.Entry(self.input_frame, textvariable=self.vars['dT_as_IHX_A'], width=18)
        self.lbl_ihx_B = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['ihx_B_lbl'])
        self.ent_ihx_B = ttk.Entry(self.input_frame, textvariable=self.vars['dT_as_IHX_B'], width=18)
        self.lbl_comp_A = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['comp_A_lbl'])
        self.comp_combo_A = ttk.Combobox(self.input_frame, textvariable=self.vars['comp_model_A'], values=self.i18n[self.current_lang]['comp_models'], state="readonly", width=25)
        self.lbl_comp_B = ttk.Label(self.input_frame, text=self.i18n[self.current_lang]['comp_B_lbl'])
        self.comp_combo_B = ttk.Combobox(self.input_frame, textvariable=self.vars['comp_model_B'], values=self.i18n[self.current_lang]['comp_models'], state="readonly", width=25)
        
        self.input_labels.extend([
            (self.lbl_ref_A, 'soa_high_lbl'),
            (self.lbl_ref_B, 'soa_low_lbl'),
            (self.lbl_t_ara, 't_ara_lbl'),
            (self.lbl_dt_hx, 'dt_hx_lbl'),
            (self.lbl_dt_ak_A, 'dt_ak_A_lbl'),
            (self.lbl_dt_as_A, 'dt_as_A_lbl'),
            (self.lbl_dt_ak_B, 'dt_ak_B_lbl'),
            (self.lbl_dt_as_B, 'dt_as_B_lbl'),
            (self.lbl_eta_A, 'eta_A_lbl'),
            (self.lbl_eta_B, 'eta_B_lbl'),
            (self.lbl_comp_A, 'comp_A_lbl'),
            (self.lbl_comp_B, 'comp_B_lbl'),
            (self.lbl_ihx_A, 'ihx_A_lbl'),
            (self.lbl_ihx_B, 'ihx_B_lbl')
        ])
        self.cascade_inputs_list = [
            (self.lbl_t_ara, self.ent_t_ara),
            (self.lbl_dt_hx, self.ent_dt_hx),
            (self.lbl_dt_ak_A, self.ent_dt_ak_A),
            (self.lbl_dt_as_A, self.ent_dt_as_A),
            (self.lbl_dt_ak_B, self.ent_dt_ak_B),
            (self.lbl_dt_as_B, self.ent_dt_as_B),
            (self.lbl_eta_A, self.ent_eta_A),
            (self.lbl_eta_B, self.ent_eta_B),
            (self.lbl_comp_A, self.comp_combo_A),
            (self.lbl_comp_B, self.comp_combo_B),
            (self.lbl_ihx_A, self.ent_ihx_A),
            (self.lbl_ihx_B, self.ent_ihx_B)
        ]
        self.cascade_inputs = [x for tpl in self.cascade_inputs_list for x in tpl]

        # Explicit entries list for font size changes
        self.input_entries = [
            self.ent_qbuh, self.ent_tbuh, self.ent_tyog,
            self.ent_dt_ak, self.ent_dt_as, self.ent_eta, self.ent_n_poly,
            self.ent_dt_as_ihx, self.ent_hl, self.ent_d_ic, self.ent_d_dis, self.ent_kb,
            self.ent_t_ara, self.ent_dt_hx, self.ent_dt_ak_A, self.ent_dt_as_A,
            self.ent_dt_ak_B, self.ent_dt_as_B, self.ent_eta_A, self.ent_eta_B,
            self.ent_ihx_A, self.ent_ihx_B
        ]

        # Calculate Button (Row 17)
        self.calc_btn = ttk.Button(self.input_frame, text=self.i18n[self.current_lang]['calc_btn'], command=self.calculate_and_plot)
        self.calc_btn.grid(row=20, column=0, columnspan=2, pady=2, sticky='ew')
        
        # Results Text with Scrollbar (Row 18)
        res_frame = ttk.Frame(self.input_frame)
        res_frame.grid(row=21, column=0, columnspan=2, pady=2, sticky='nsew')
        
        self.res_text = tk.Text(res_frame, width=58, height=11, font=('Consolas', 11))
        self.res_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.scrollbar = ttk.Scrollbar(res_frame, command=self.res_text.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.res_text.config(yscrollcommand=self.scrollbar.set)
        
        # Font Control (Row 19)
        self.font_ctrl_frame = ttk.Frame(self.input_frame)
        self.font_ctrl_frame.grid(row=22, column=0, columnspan=2, pady=0)
        
        self.lbl_font = ttk.Label(self.font_ctrl_frame, text=self.i18n[self.current_lang]['font_size_lbl'])
        self.lbl_font.pack(side=tk.LEFT, padx=(0, 5))
        
        self.btn_font_dec = ttk.Button(self.font_ctrl_frame, text="-", width=3, command=self.decrease_font)
        self.btn_font_dec.pack(side=tk.LEFT, padx=2)
        
        self.btn_font_inc = ttk.Button(self.font_ctrl_frame, text="+", width=3, command=self.increase_font)
        self.btn_font_inc.pack(side=tk.LEFT, padx=2)
        
        # Initial Font config
        self.update_input_font()
        
        # Right Panel - Graphs
        graph_frame = ttk.Frame(content_frame)
        graph_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.notebook = ttk.Notebook(graph_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # P-h Tab
        self.tab_ph = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_ph, text=self.i18n[self.current_lang]['ph_tab'])
        
        self.fig_ph, self.ax_ph = plt.subplots(1, 1, figsize=(8, 6))
        self.fig_ph.tight_layout(pad=3.0)
        self.canvas_ph = FigureCanvasTkAgg(self.fig_ph, master=self.tab_ph)
        self.canvas_ph.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # T-s Tab
        self.tab_ts = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_ts, text=self.i18n[self.current_lang]['ts_tab'])
        
        self.fig_ts, self.ax_ts = plt.subplots(1, 1, figsize=(8, 6))
        self.fig_ts.tight_layout(pad=3.0)
        self.canvas_ts = FigureCanvasTkAgg(self.fig_ts, master=self.tab_ts)
        self.canvas_ts.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Table Tab
        self.tab_table = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_table, text=self.i18n[self.current_lang]['table_tab'])
        
        # Create Treeview table for Table tab
        self.tree_table = self.create_state_table(self.tab_table)
        
        # Initialize dynamic inputs visibility based on initial "yok" state
        self.toggle_ihx_visibility()
        
    def increase_font(self):
        if self.input_font_size < 24:
            self.input_font_size += 1
            self.update_input_font()
            
    def decrease_font(self):
        if self.input_font_size > 6:
            self.input_font_size -= 1
            self.update_input_font()
            
    def update_input_font(self):
        base_font_family = 'Segoe UI'
        base_font = (base_font_family, self.input_font_size)
        bold_font = (base_font_family, self.input_font_size, 'bold')
        console_font = ('Consolas', self.input_font_size)
        
        style = ttk.Style()
        
        style.configure('TLabel', font=base_font)
        style.configure('TEntry', font=base_font)
        style.configure('TCombobox', font=base_font)
        style.configure('TButton', font=bold_font)
        style.configure('TLabelframe.Label', font=bold_font) 
        
        self.res_text.configure(font=console_font)
        
        # Explicitly configure widget fonts because style alone often misses entries in ttk
        if hasattr(self, 'input_entries'):
            for ent in self.input_entries:
                ent.configure(font=base_font)
        if hasattr(self, 'ref_combo'):
            self.ref_combo.configure(font=base_font)
        if hasattr(self, 'ref_combo_A'):
            self.ref_combo_A.configure(font=base_font)
        if hasattr(self, 'ref_combo_B'):
            self.ref_combo_B.configure(font=base_font)
        if hasattr(self, 'cycle_type_combo'):
            self.cycle_type_combo.configure(font=base_font)
        if hasattr(self, 'comp_combo'):
            self.comp_combo.configure(font=base_font)
        if hasattr(self, 'comp_combo_A'):
            self.comp_combo_A.configure(font=base_font)
        if hasattr(self, 'comp_combo_B'):
            self.comp_combo_B.configure(font=base_font)
        
        new_width = max(35, 58 - (self.input_font_size - 11) * 2)
        new_height = max(7, 20 - self.input_font_size)  # Keep overall height from overflowing, scrollbar helps
        self.res_text.configure(width=int(new_width), height=int(new_height))
        
        self.root.update_idletasks()

    def create_state_table(self, parent):
        columns = ('state', 'T', 'P_kpa', 'P_bar', 'h', 's')
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=10)
        
        # Scrollbars for treeview
        vsb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Update column headings depending on language
        self.update_table_headings(tree)
        
        # Set column widths and alignments
        tree.column('state', width=60, anchor='center')
        tree.column('T', width=110, anchor='center')
        tree.column('P_kpa', width=115, anchor='center')
        tree.column('P_bar', width=100, anchor='center')
        tree.column('h', width=115, anchor='center')
        tree.column('s', width=115, anchor='center')
        
        return tree

    def update_table_headings(self, tree):
        is_tr = (self.current_lang == 'tr')
        headers = {
            'state': 'Nokta' if is_tr else 'State',
            'T': 'T [°C]',
            'P_kpa': 'P [kPa]',
            'P_bar': 'P [bar]',
            'h': 'h [kJ/kg]',
            's': 's [kJ/kg-K]'
        }
        for col, text in headers.items():
            tree.heading(col, text=text)

    def update_state_tables(self, res):
        # Clear previous rows
        for item in self.tree_table.get_children():
            self.tree_table.delete(item)
            
        # Get points list from res
        points = res.get('points', [])
        for pt in points:
            if not pt.get('active', True):
                continue
            
            label = pt['label']
            T_val = pt['T']
            P_val = pt['P'] # in kPa
            P_bar_val = P_val / 100.0
            h_val = pt['h']
            s_val = pt['s']
            
            # Insert into treeview
            self.tree_table.insert('', tk.END, values=(
                label,
                f"{T_val:.2f}",
                f"{P_val:.1f}",
                f"{P_bar_val:.2f}",
                f"{h_val:.2f}",
                f"{s_val:.4f}"
            ))

    def toggle_ihx_visibility(self):
        # 1. Hide all inputs first using grid_remove
        for widget in [self.lbl_ref, self.ref_combo,
                       self.lbl_dt_ak, self.ent_dt_ak,
                       self.lbl_dt_as, self.ent_dt_as,
                       self.lbl_eta, self.ent_eta,
                       self.lbl_n_poly, self.ent_n_poly,
                       self.lbl_comp, self.comp_combo,
                       self.lbl_ihx, self.ihx_combo,
                       self.lbl_dt_as_ihx, self.ent_dt_as_ihx,
                       self.lbl_hl, self.ent_hl,
                       self.ihx_toggle_cb,
                       self.lbl_d_ic, self.ent_d_ic,
                       self.lbl_d_dis, self.ent_d_dis,
                       self.lbl_kb, self.ent_kb,
                       self.lbl_comp_A, self.comp_combo_A,
                       self.lbl_comp_B, self.comp_combo_B]:
            widget.grid_remove()
            
        for widget in self.cascade_inputs + [self.lbl_ref_A, self.ref_combo_A, self.lbl_ref_B, self.ref_combo_B]:
            widget.grid_remove()
            
        # 2. Grid the cycle type and common inputs (always visible)
        self.lbl_cycle_type.grid(row=0, column=0, sticky='w', pady=1)
        self.cycle_type_combo.grid(row=0, column=1, pady=1)
        self.lbl_qbuh.grid(row=1, column=0, sticky='w', pady=1)
        self.ent_qbuh.grid(row=1, column=1, pady=1)
        self.lbl_tbuh.grid(row=2, column=0, sticky='w', pady=1)
        self.ent_tbuh.grid(row=2, column=1, pady=1)
        self.lbl_tyog.grid(row=3, column=0, sticky='w', pady=1)
        self.ent_tyog.grid(row=3, column=1, pady=1)
        
        cycle_val = self.vars['cycle_type'].get()
        is_cascade = (cycle_val in ["Kaskad", "Cascade"])
        
        if not is_cascade:
            # Tek Kademeli (Single Stage)
            self.lbl_ref.grid(row=4, column=0, sticky='w', pady=1)
            self.ref_combo.grid(row=4, column=1, pady=1)
            self.lbl_dt_ak.grid(row=5, column=0, sticky='w', pady=1)
            self.ent_dt_ak.grid(row=5, column=1, pady=1)
            self.lbl_dt_as.grid(row=6, column=0, sticky='w', pady=1)
            self.ent_dt_as.grid(row=6, column=1, pady=1)
            self.lbl_eta.grid(row=7, column=0, sticky='w', pady=1)
            self.ent_eta.grid(row=7, column=1, pady=1)
            self.lbl_n_poly.grid(row=8, column=0, sticky='w', pady=1)
            self.ent_n_poly.grid(row=8, column=1, pady=1)
            self.lbl_comp.grid(row=9, column=0, sticky='w', pady=1)
            self.comp_combo.grid(row=9, column=1, pady=1)
            self.lbl_ihx.grid(row=10, column=0, sticky='w', pady=1)
            self.ihx_combo.grid(row=10, column=1, pady=1)
            
            ihx_val = self.vars['IHX_var_yok'].get()
            ihx_active = (ihx_val in ["var", "yes"])
            if ihx_active:
                self.lbl_dt_as_ihx.grid(row=11, column=0, sticky='w', pady=1)
                self.ent_dt_as_ihx.grid(row=11, column=1, pady=1)
                self.lbl_hl.grid(row=12, column=0, sticky='w', pady=1)
                self.ent_hl.grid(row=12, column=1, pady=1)
                self.ihx_toggle_cb.grid(row=13, column=0, columnspan=2, sticky='w', pady=2)
                
                sizing_active = self.vars['IHX_boyutlandirma'].get()
                if sizing_active:
                    self.lbl_d_ic.grid(row=14, column=0, sticky='w', pady=1)
                    self.ent_d_ic.grid(row=14, column=1, pady=1)
                    self.lbl_d_dis.grid(row=15, column=0, sticky='w', pady=1)
                    self.ent_d_dis.grid(row=15, column=1, pady=1)
                    self.lbl_kb.grid(row=16, column=0, sticky='w', pady=1)
                    self.ent_kb.grid(row=16, column=1, pady=1)
            else:
                self.vars['dT_as_IHX'].set(0.0001)
        else:
            # Kaskad (Cascade)
            if self.vars['T_buh'].get() >= self.vars['T_ara_yog'].get():
                self.vars['T_buh'].set(-15.0)
                self.vars['T_ara_yog'].set(0.0)
                self.vars['T_yog'].set(35.0)
                
            self.lbl_ref_A.grid(row=4, column=0, sticky='w', pady=1)
            self.ref_combo_A.grid(row=4, column=1, pady=1)
            self.lbl_ref_B.grid(row=5, column=0, sticky='w', pady=1)
            self.ref_combo_B.grid(row=5, column=1, pady=1)
            self.lbl_t_ara.grid(row=6, column=0, sticky='w', pady=1)
            self.ent_t_ara.grid(row=6, column=1, pady=1)
            self.lbl_dt_hx.grid(row=7, column=0, sticky='w', pady=1)
            self.ent_dt_hx.grid(row=7, column=1, pady=1)
            self.lbl_dt_ak_A.grid(row=8, column=0, sticky='w', pady=1)
            self.ent_dt_ak_A.grid(row=8, column=1, pady=1)
            self.lbl_dt_as_A.grid(row=9, column=0, sticky='w', pady=1)
            self.ent_dt_as_A.grid(row=9, column=1, pady=1)
            self.lbl_dt_ak_B.grid(row=10, column=0, sticky='w', pady=1)
            self.ent_dt_ak_B.grid(row=10, column=1, pady=1)
            self.lbl_dt_as_B.grid(row=11, column=0, sticky='w', pady=1)
            self.ent_dt_as_B.grid(row=11, column=1, pady=1)
            self.lbl_eta_A.grid(row=12, column=0, sticky='w', pady=1)
            self.ent_eta_A.grid(row=12, column=1, pady=1)
            self.lbl_eta_B.grid(row=13, column=0, sticky='w', pady=1)
            self.ent_eta_B.grid(row=13, column=1, pady=1)
            self.lbl_comp_A.grid(row=14, column=0, sticky='w', pady=1)
            self.comp_combo_A.grid(row=14, column=1, pady=1)
            self.lbl_comp_B.grid(row=15, column=0, sticky='w', pady=1)
            self.comp_combo_B.grid(row=15, column=1, pady=1)
            self.lbl_ihx_A.grid(row=16, column=0, sticky='w', pady=1)
            self.ent_ihx_A.grid(row=16, column=1, pady=1)
            self.lbl_ihx_B.grid(row=17, column=0, sticky='w', pady=1)
            self.ent_ihx_B.grid(row=17, column=1, pady=1)
            
        self.root.update_idletasks()
        
    def switch_language(self, lang):
        if self.current_lang == lang:
            return
        self.current_lang = lang
        texts = self.i18n[lang]
        
        self.root.title(texts['title'])
        self.input_frame.configure(text=texts['inputs_title'])
        self.sub_lbl1.configure(text=texts['sub1'])
        self.sub_lbl2.configure(text=texts['sub2'])
        self.about_lbl.configure(text=texts['about_btn'])
        self.help_lbl.configure(text=texts['help_btn'])
        self.lbl_ref.configure(text=texts['ref_label'])
        self.lbl_font.configure(text=texts['font_size_lbl'])
        
        if hasattr(self, 'report_btn'):
            self.report_btn.configure(text=texts.get('report_btn', 'Rapor Al'))
        
        for lbl, key in self.input_labels:
            lbl.configure(text=texts[key])
            
        self.lbl_comp.configure(text=texts['comp_label'])
        if hasattr(self, 'lbl_comp_A'):
            self.lbl_comp_A.configure(text=texts['comp_A_lbl'])
        if hasattr(self, 'lbl_comp_B'):
            self.lbl_comp_B.configure(text=texts['comp_B_lbl'])
        
        current_model_idx = self.comp_combo.current()
        self.comp_combo.configure(values=texts['comp_models'])
        if current_model_idx >= 0:
            self.comp_combo.current(current_model_idx)
            self.vars['comp_model'].set(texts['comp_models'][current_model_idx])
        
        if hasattr(self, 'comp_combo_A'):
            idx_a = self.comp_combo_A.current()
            self.comp_combo_A.configure(values=texts['comp_models'])
            if idx_a >= 0:
                self.comp_combo_A.current(idx_a)
                self.vars['comp_model_A'].set(texts['comp_models'][idx_a])
        if hasattr(self, 'comp_combo_B'):
            idx_b = self.comp_combo_B.current()
            self.comp_combo_B.configure(values=texts['comp_models'])
            if idx_b >= 0:
                self.comp_combo_B.current(idx_b)
                self.vars['comp_model_B'].set(texts['comp_models'][idx_b])

        if hasattr(self, 'lbl_cycle_type'):
            self.lbl_cycle_type.configure(text=texts['cycle_type_lbl'])
        if hasattr(self, 'cycle_type_combo'):
            curr_idx = self.cycle_type_combo.current()
            self.cycle_type_combo.configure(values=texts['cycle_type_options'])
            if curr_idx >= 0:
                self.cycle_type_combo.current(curr_idx)
                self.vars['cycle_type'].set(texts['cycle_type_options'][curr_idx])
                
        if hasattr(self, 'lbl_ihx'):
            self.lbl_ihx.configure(text=texts['ihx_label'])
        if hasattr(self, 'ihx_combo'):
            curr_idx = self.ihx_combo.current()
            self.ihx_combo.configure(values=texts['ihx_options'])
            if curr_idx >= 0:
                self.ihx_combo.current(curr_idx)
                self.vars['IHX_var_yok'].set(texts['ihx_options'][curr_idx])
        if hasattr(self, 'ihx_toggle_cb'):
            self.ihx_toggle_cb.configure(text=texts['ihx_sizing'])
            
        if hasattr(self, 'tree_table'):
            self.update_table_headings(self.tree_table)

        self.calc_btn.configure(text=texts['calc_btn'])
        self.notebook.tab(self.tab_ph, text=texts['ph_tab'])
        self.notebook.tab(self.tab_ts, text=texts['ts_tab'])
        self.notebook.tab(self.tab_table, text=texts['table_tab'])
        
        self.toggle_ihx_visibility()

    def calculate_and_plot(self):
        try:
            cycle_val = self.vars['cycle_type'].get()
            is_cascade = (cycle_val in ["Kaskad", "Cascade"])
            is_tr = (self.current_lang == 'tr')
            
            if is_cascade:
                inputs = {
                    'cycle_type': 'Kaskad',
                    'SoA_A': self.vars['SoA_A'].get(),
                    'SoA_B': self.vars['SoA_B'].get(),
                    'Q_buh': self.vars['Q_buh'].get(),
                    'T_buh': self.vars['T_buh'].get(),
                    'T_yog': self.vars['T_yog'].get(),
                    'T_ara_yog': self.vars['T_ara_yog'].get(),
                    'dT_hx': self.vars['dT_hx'].get(),
                    'dT_ak_A': self.vars['dT_ak_A'].get(),
                    'dT_as_A': self.vars['dT_as_A'].get(),
                    'dT_ak_B': self.vars['dT_ak_B'].get(),
                    'dT_as_B': self.vars['dT_as_B'].get(),
                    'eta_komp_A': self.vars['eta_komp_A'].get(),
                    'eta_komp_B': self.vars['eta_komp_B'].get(),
                    'comp_model_A': int(self.vars['comp_model_A'].get().split(' - ')[0]),
                    'comp_model_B': int(self.vars['comp_model_B'].get().split(' - ')[0]),
                    'ihx_A': self.vars['dT_as_IHX_A'].get() > 1e-4,
                    'dT_as_IHX_A': self.vars['dT_as_IHX_A'].get(),
                    'ihx_B': self.vars['dT_as_IHX_B'].get() > 1e-4,
                    'dT_as_IHX_B': self.vars['dT_as_IHX_B'].get()
                }
            else:
                ihx_val = self.vars['IHX_var_yok'].get()
                ihx_enabled = (ihx_val == 'var' if is_tr else ihx_val == 'yes')
                inputs = {
                    'cycle_type': 'Tek Kademeli',
                    'SoA': self.vars['SoA'].get(),
                    'Q_buh': self.vars['Q_buh'].get(),
                    'T_buh': self.vars['T_buh'].get(),
                    'T_yog': self.vars['T_yog'].get(),
                    'dT_ak': self.vars['dT_ak'].get(),
                    'dT_as': self.vars['dT_as'].get(),
                    'dT_as_IHX': self.vars['dT_as_IHX'].get(),
                    'D_ic': self.vars['D_ic'].get(),
                    'D_dis': self.vars['D_dis'].get(),
                    'kb': self.vars['kb'].get(),
                    'eta_komp': self.vars['eta_komp'].get(),
                    'h_l': self.vars['h_l'].get(),
                    'n_poly': self.vars['n_poly'].get(),
                    'comp_model': int(self.vars['comp_model'].get().split(" - ")[0]),
                    'ihx_enabled': ihx_enabled
                }
            
            res = stim_math.run_simulation(inputs)
            self.last_res = res
            self.last_inputs = inputs
            
            # Display Results
            self.res_text.delete(1.0, tk.END)
            
            if is_cascade:
                ref_high_lbl = "SoA Yüksek (High Cycle A)" if is_tr else "Ref High (High Cycle A)"
                ref_low_lbl = "SoA Alçak (Low Cycle B)" if is_tr else "Ref Low (Low Cycle B)"
                evap_lbl = "Buharlaştırıcı (Evaporator)"
                cond_lbl = "Yoğuşturucu (Kondenser)" if is_tr else "Condenser"
                cascade_hx_lbl = "Ara HX (Cascade HX)"
                mdot_high_lbl = "m_A (Yüksek/High)"
                mdot_low_lbl = "m_B (Alçak/Low)"
                comp_power_high_lbl = "Kompresör gücü Yüksek (Comp A Power)" if is_tr else "High Compressor Power"
                comp_power_low_lbl = "Kompresör gücü Alçak (Comp B Power)" if is_tr else "Low Compressor Power"
                comp_power_total_lbl = "Toplam Kompresör gücü (Total Comp Power)" if is_tr else "Total Compressor Power"
                cop_lbl = "Soğutma Tesir Katsayısı STK (COP)" if is_tr else "Coefficient of Performance COP"
                
                text_out = (
                    self.i18n[self.current_lang]['res_header'] +
                    f"{ref_high_lbl}: {inputs['SoA_A']}\n"
                    f"{ref_low_lbl}: {inputs['SoA_B']}\n"
                    f"{evap_lbl}: {res['P_buh_c']:.1f} kPa / {res['P_buh_c']/100:.2f} bar   q_buh = {inputs['Q_buh']:.2f} kW\n"
                    f"{cascade_hx_lbl}: P_cond_B = {res['P_mid_B']:.1f} kPa, P_evap_A = {res['P_mid_A']:.1f} kPa\n"
                    f"{cond_lbl}: {res['P_yog']:.1f} kPa / {res['P_yog']/100:.2f} bar\n"
                    f"{mdot_low_lbl}: {res['mdot_B']:.4f} kg/s\n"
                    f"{mdot_high_lbl}: {res['mdot_A']:.4f} kg/s\n"
                    f"{comp_power_low_lbl} = {res['W_comp_B_kw']:.2f} kW\n"
                    f"{comp_power_high_lbl} = {res['W_comp_A_kw']:.2f} kW\n"
                    f"{comp_power_total_lbl} = {res['W_net_kw']:.2f} kW\n"
                    f"{cop_lbl}: {res['EER_p']:.2f}\n"
                )
            else:
                q_yog_kw = res['mdot'] * (res['h_komp_c'] - res['h_yog_c'])
                comp_work_lbl = "Özgül kompresör işi" if is_tr else "Specific compressor work"
                comp_power_lbl = "Kompresör gücü" if is_tr else "Compressor power"
                evap_energy_lbl = "Özgül buharlaştırıcı enerji farkı" if is_tr else "Specific evaporator enthalpy difference"
                cop_lbl = "Soğutma Tesir Katsayısı STK (COP)" if is_tr else "Coefficient of Performance COP"
                
                text_out = (
                    self.i18n[self.current_lang]['res_header'] +
                    f"SoA: {inputs['SoA']}\n"
                    f"Buharlaştırıcı (Evaporator): {res['P_buh_c']:.1f} kPa / {res['P_buh_c']/100:.2f} bar   q_buh = {inputs['Q_buh']:.2f} kW\n"
                    f"Yoğuşturucu (Kondenser): {res['P_yog']:.1f} kPa / {res['P_yog']/100:.2f} bar   q_yog = {q_yog_kw:.2f} kW\n"
                    f"mdot: {res['mdot']:.4f} kg/s\n"
                    f"{comp_work_lbl} = {res['W_comp_p']:.2f} [kJ/kg]\n"
                    f"{comp_power_lbl} = {res['mdot'] * res['W_comp_p']:.2f} [kW]\n"
                    f"{evap_energy_lbl} = {res['Q_buh']:.2f} [kJ/kg]\n"
                    f"{cop_lbl}: {res['EER_p']:.2f}\n\n"
                )
            self.res_text.insert(tk.END, text_out)
            
            ref_fluid = inputs['SoA_A'] if is_cascade else inputs['SoA']
            self.draw_graphs(ref_fluid, res)
            self.update_state_tables(res)
            
        except Exception as e:
            messagebox.showerror("Hesaplama Hatası", f"Bir hata oluştu:\n{str(e)}")

    def _draw_diagrams_on_axes(self, ax_ph, ax_ts, ref, res, lang):
        ax_ph.clear()
        ax_ts.clear()
        
        is_cascade = (res.get('cycle_type') == 'Kaskad')
        is_tr = (lang == 'tr')
        
        if is_cascade:
            ref_A = res['SoA_A']
            ref_B = res['SoA_B']
            
            # Helper to draw saturation dome
            def draw_dome(fluid, color, alpha):
                try:
                    T_crit = CP.PropsSI('TCRIT', fluid) - 0.1
                    T_min = CP.PropsSI('TMIN', fluid)
                    # Use a safe range for saturation dome
                    T_sat_range = np.linspace(T_min, T_crit, 100)
                    h_liq, h_vap = [], []
                    p_sat = []
                    s_liq, s_vap = [], []
                    T_sat_C = []
                    
                    for T in T_sat_range:
                        try:
                            hl = CP.PropsSI('H', 'T', T, 'Q', 0, fluid) / 1000.0
                            hv = CP.PropsSI('H', 'T', T, 'Q', 1, fluid) / 1000.0
                            p = CP.PropsSI('P', 'T', T, 'Q', 0, fluid) / 1000.0
                            sl = CP.PropsSI('S', 'T', T, 'Q', 0, fluid) / 1000.0
                            sv = CP.PropsSI('S', 'T', T, 'Q', 1, fluid) / 1000.0
                            
                            h_liq.append(hl)
                            h_vap.append(hv)
                            p_sat.append(p)
                            s_liq.append(sl)
                            s_vap.append(sv)
                            T_sat_C.append(T - 273.15)
                        except:
                            pass
                    
                    ax_ph.plot(h_liq, p_sat, color=color, linestyle='-', alpha=alpha)
                    ax_ph.plot(h_vap, p_sat, color=color, linestyle='-', alpha=alpha)
                    ax_ts.plot(s_liq, T_sat_C, color=color, linestyle='-', alpha=alpha)
                    ax_ts.plot(s_vap, T_sat_C, color=color, linestyle='-', alpha=alpha)
                except:
                    pass
            
            # Draw Domes for A and B
            draw_dome(ref_A, 'dimgray', 0.5)
            draw_dome(ref_B, 'darkgray', 0.5)
            
            # Helper method for evaluating specific Temp and Entropy at a state
            def get_ts(P_kpa, H_kj, fluid):
                try:
                    T_val = CP.PropsSI('T', 'P', P_kpa * 1000.0, 'H', H_kj * 1000.0, fluid) - 273.15
                    S_val = CP.PropsSI('S', 'P', P_kpa * 1000.0, 'H', H_kj * 1000.0, fluid) / 1000.0
                    return T_val, S_val
                except:
                    return None, None

            # Evaluate intermediate states for physical curved lines in T-s
            def plot_ph_ts_line_real(p1, h1, p2, h2, color, fluid, n_points=100):
                p_range = np.linspace(p1, p2, n_points)
                h_range = np.linspace(h1, h2, n_points)
                ax_ph.plot([h1, h2], [p1, p2], color=color, linewidth=2)
                T_arr, S_arr = [], []
                for p, h in zip(p_range, h_range):
                    t, s = get_ts(p, h, fluid)
                    if t is not None:
                        T_arr.append(t)
                        S_arr.append(s)
                if T_arr:
                    ax_ts.plot(S_arr, T_arr, color=color, linewidth=2)

            def plot_ph_ts_line_straight(p1, h1, p2, h2, color, fluid):
                ax_ph.plot([h1, h2], [p1, p2], color=color, linewidth=2)
                t1, s1 = get_ts(p1, h1, fluid)
                t2, s2 = get_ts(p2, h2, fluid)
                if t1 is not None and t2 is not None:
                    ax_ts.plot([s1, s2], [t1, t2], color=color, linewidth=2)
            
            pts = {pt['label']: pt for pt in res['points']}
            act = lambda k: k in pts and pts[k].get('active', True)
            cB = pts["1''"] if act("1''") else pts['1']   # low compressor inlet
            lB = pts["3''"] if act("3''") else pts['3']   # low valve inlet
            cA = pts["5''"] if act("5''") else pts['5']   # high compressor inlet
            lA = pts["7''"] if act("7''") else pts['7']   # high valve inlet
            if act("1''"): plot_ph_ts_line_real(pts['1']['P'], pts['1']['h'], cB['P'], cB['h'], 'royalblue', ref_B)
            if act("3''"): plot_ph_ts_line_real(pts['3']['P'], pts['3']['h'], lB['P'], lB['h'], 'royalblue', ref_B)
            if act("5''"): plot_ph_ts_line_real(pts['5']['P'], pts['5']['h'], cA['P'], cA['h'], 'crimson', ref_A)
            if act("7''"): plot_ph_ts_line_real(pts['7']['P'], pts['7']['h'], lA['P'], lA['h'], 'crimson', ref_A)
            
            # --- Draw Cycle B (Low) in royalblue ---
            # 1 -> 2 (Compressor B)
            plot_ph_ts_line_straight(cB['P'], cB['h'], pts['2']['P'], pts['2']['h'], 'royalblue', ref_B)
            # 2 -> 3 (Condensation B)
            try:
                h_sat_v_B = CP.PropsSI('H', 'P', pts['2']['P'] * 1000.0, 'Q', 1, ref_B) / 1000.0
                h_sat_l_B = CP.PropsSI('H', 'P', pts['2']['P'] * 1000.0, 'Q', 0, ref_B) / 1000.0
            except:
                h_sat_v_B = None
                h_sat_l_B = None
            
            path_h_B = [pts['2']['h']]
            if h_sat_v_B is not None and pts['2']['h'] > h_sat_v_B > pts['3']['h']:
                path_h_B.append(h_sat_v_B)
            if h_sat_l_B is not None and pts['2']['h'] > h_sat_l_B > pts['3']['h']:
                path_h_B.append(h_sat_l_B)
            path_h_B.append(pts['3']['h'])
            path_h_B = sorted(list(set(path_h_B)), reverse=True)
            for i in range(len(path_h_B)-1):
                plot_ph_ts_line_real(pts['2']['P'], path_h_B[i], pts['2']['P'], path_h_B[i+1], 'royalblue', ref_B)
                
            # 3 -> 4 (Expansion B)
            plot_ph_ts_line_straight(lB['P'], lB['h'], pts['4']['P'], pts['4']['h'], 'royalblue', ref_B)
            # 4 -> 1 (Evaporation B)
            try:
                h_sat_v_B_ev = CP.PropsSI('H', 'P', pts['1']['P'] * 1000.0, 'Q', 1, ref_B) / 1000.0
            except:
                h_sat_v_B_ev = None
            path_h_ev_B = [pts['4']['h']]
            if h_sat_v_B_ev is not None and pts['1']['h'] > h_sat_v_B_ev > pts['4']['h']:
                path_h_ev_B.append(h_sat_v_B_ev)
            path_h_ev_B.append(pts['1']['h'])
            path_h_ev_B = sorted(list(set(path_h_ev_B)))
            for i in range(len(path_h_ev_B)-1):
                plot_ph_ts_line_real(pts['1']['P'], path_h_ev_B[i], pts['1']['P'], path_h_ev_B[i+1], 'royalblue', ref_B)
                
            # --- Draw Cycle A (High) in crimson ---
            # 5 -> 6 (Compressor A)
            plot_ph_ts_line_straight(cA['P'], cA['h'], pts['6']['P'], pts['6']['h'], 'crimson', ref_A)
            # 6 -> 7 (Condensation A)
            try:
                h_sat_v_A = CP.PropsSI('H', 'P', pts['6']['P'] * 1000.0, 'Q', 1, ref_A) / 1000.0
                h_sat_l_A = CP.PropsSI('H', 'P', pts['6']['P'] * 1000.0, 'Q', 0, ref_A) / 1000.0
            except:
                h_sat_v_A = None
                h_sat_l_A = None
            
            path_h_A = [pts['6']['h']]
            if h_sat_v_A is not None and pts['6']['h'] > h_sat_v_A > pts['7']['h']:
                path_h_A.append(h_sat_v_A)
            if h_sat_l_A is not None and pts['6']['h'] > h_sat_l_A > pts['7']['h']:
                path_h_A.append(h_sat_l_A)
            path_h_A.append(pts['7']['h'])
            path_h_A = sorted(list(set(path_h_A)), reverse=True)
            for i in range(len(path_h_A)-1):
                plot_ph_ts_line_real(pts['6']['P'], path_h_A[i], pts['6']['P'], path_h_A[i+1], 'crimson', ref_A)
                
            # 7 -> 8 (Expansion A)
            plot_ph_ts_line_straight(lA['P'], lA['h'], pts['8']['P'], pts['8']['h'], 'crimson', ref_A)
            # 8 -> 5 (Evaporation A)
            try:
                h_sat_v_A_ev = CP.PropsSI('H', 'P', pts['5']['P'] * 1000.0, 'Q', 1, ref_A) / 1000.0
            except:
                h_sat_v_A_ev = None
            path_h_ev_A = [pts['8']['h']]
            if h_sat_v_A_ev is not None and pts['5']['h'] > h_sat_v_A_ev > pts['8']['h']:
                path_h_ev_A.append(h_sat_v_A_ev)
            path_h_ev_A.append(pts['5']['h'])
            path_h_ev_A = sorted(list(set(path_h_ev_A)))
            for i in range(len(path_h_ev_A)-1):
                plot_ph_ts_line_real(pts['5']['P'], path_h_ev_A[i], pts['5']['P'], path_h_ev_A[i+1], 'crimson', ref_A)

            # Draw markers & labels
            for pt in res['points']:
                if not pt.get('active', True):
                    continue
                lbl = pt['label']
                color = 'royalblue' if lbl.rstrip("'") in ['1', '2', '3', '4'] else 'crimson'
                ax_ph.plot(pt['h'], pt['P'], 'o', color=color, markersize=5, zorder=5)
                ax_ts.plot(pt['s'], pt['T'], 'o', color=color, markersize=5, zorder=5)
                
                offset_x, offset_y = 5, 5
                if lbl in ['1', '5']:
                    offset_x, offset_y = -10, 5
                elif lbl in ['2', '6']:
                    offset_x, offset_y = 5, -15
                elif lbl in ['3', '7']:
                    offset_x, offset_y = -10, 10
                elif lbl in ['4', '8']:
                    offset_x, offset_y = -15, -15
                
                ax_ph.annotate(lbl, xy=(pt['h'], pt['P']), xytext=(offset_x, offset_y),
                               textcoords="offset points", color=color, fontsize=11, fontweight="bold", zorder=6)
                ax_ts.annotate(lbl, xy=(pt['s'], pt['T']), xytext=(offset_x, offset_y),
                               textcoords="offset points", color=color, fontsize=11, fontweight="bold", zorder=6)
            
            ax_ph.set_yscale('log')
            ax_ph.set_xlabel('Enthalpy, h (kJ/kg)')
            ax_ph.set_ylabel('Pressure, P (kPa)')
            ax_ph.set_title(f"P-h {'Diyagramı' if is_tr else 'Diagram'} ({ref_A} / {ref_B})")
            ax_ph.grid(True, linestyle=':', alpha=0.6, which='both')
            
            ax_ts.set_xlabel('Entropy, s (kJ/kg-K)')
            ax_ts.set_ylabel('Temperature, T (°C)')
            ax_ts.set_title(f"T-s {'Diyagramı' if is_tr else 'Diagram'} ({ref_A} / {ref_B})")
            ax_ts.grid(True, linestyle=':', alpha=0.6, which='both')
            
            # Legends
            import matplotlib.lines as mlines
            lbl_A = f"Yüksek Çevrim A ({ref_A})" if is_tr else f"High Cycle A ({ref_A})"
            lbl_B = f"Alçak Çevrim B ({ref_B})" if is_tr else f"Low Cycle B ({ref_B})"
            
            line_A_legend = mlines.Line2D([], [], color='crimson', label=lbl_A, linewidth=2)
            line_B_legend = mlines.Line2D([], [], color='royalblue', label=lbl_B, linewidth=2)
            
            ax_ph.legend(handles=[line_A_legend, line_B_legend], loc='best')
            ax_ts.legend(handles=[line_A_legend, line_B_legend], loc='best')

        else:
            # Saturation Dome Data
            T_crit = CP.PropsSI('TCRIT', ref) - 0.1
            T_min = CP.PropsSI('TMIN', ref)
            T_sat_range = np.linspace(max(T_min, res['T6'] - 20 + 273.15), T_crit, 100)
            
            h_liq, h_vap = [], []
            p_sat = []
            s_liq, s_vap = [], []
            T_sat_C = []
            
            for T in T_sat_range:
                try:
                    hl = CP.PropsSI('H', 'T', T, 'Q', 0, ref) / 1000.0
                    hv = CP.PropsSI('H', 'T', T, 'Q', 1, ref) / 1000.0
                    p = CP.PropsSI('P', 'T', T, 'Q', 0, ref) / 1000.0
                    sl = CP.PropsSI('S', 'T', T, 'Q', 0, ref) / 1000.0
                    sv = CP.PropsSI('S', 'T', T, 'Q', 1, ref) / 1000.0
                    
                    h_liq.append(hl)
                    h_vap.append(hv)
                    p_sat.append(p)
                    s_liq.append(sl)
                    s_vap.append(sv)
                    T_sat_C.append(T - 273.15)
                except:
                    pass
                    
            # P-h Diagram Dome
            ax_ph.plot(h_liq, p_sat, 'k-', alpha=0.5)
            ax_ph.plot(h_vap, p_sat, 'k-', alpha=0.5)
    
            # T-s Diagram Dome
            ax_ts.plot(s_liq, T_sat_C, 'k-', alpha=0.5)
            ax_ts.plot(s_vap, T_sat_C, 'k-', alpha=0.5)
            
            # Cycle Points from math calculation
            res_h_kv = res['h_kv']
            res_P_yog = res['P_yog']
            res_P_buh_c = res['P_buh_c']
            res_h_buh_g = res['h_buh_g']
            res_h_buh_c = res['h_buh_c']
            res_h_ak = res['h_ak']
            res_H1 = res['H1']
            res_h_komp_c = res['h_komp_c']
            res_h_yog_c = res['h_yog_c']
    
            # Helper method for evaluating specific Temp and Entropy at a state
            def get_ts(P_kpa, H_kj):
                try:
                    T_val = CP.PropsSI('T', 'P', P_kpa * 1000.0, 'H', H_kj * 1000.0, ref) - 273.15
                    S_val = CP.PropsSI('S', 'P', P_kpa * 1000.0, 'H', H_kj * 1000.0, ref) / 1000.0
                    return T_val, S_val
                except:
                    return None, None
    
            # Evaluate intermediate states for physical curved lines in T-s
            def plot_ph_ts_line_real(p1, h1, p2, h2, n_points=100):
                p_range = np.linspace(p1, p2, n_points)
                h_range = np.linspace(h1, h2, n_points)
                
                ax_ph.plot([h1, h2], [p1, p2], 'r-', linewidth=2)
                
                T_arr, S_arr = [], []
                for p, h in zip(p_range, h_range):
                    t, s = get_ts(p, h)
                    if t is not None:
                        T_arr.append(t)
                        S_arr.append(s)
                
                if T_arr:
                    ax_ts.plot(S_arr, T_arr, 'r-', linewidth=2)
    
            # Draw a perfectly straight line between two states in T-s diagram
            def plot_ph_ts_line_straight(p1, h1, p2, h2):
                ax_ph.plot([h1, h2], [p1, p2], 'r-', linewidth=2)
                
                t1, s1 = get_ts(p1, h1)
                t2, s2 = get_ts(p2, h2)
                if t1 is not None and t2 is not None:
                    ax_ts.plot([s1, s2], [t1, t2], 'r-', linewidth=2)
    
            # Cycle Process plotting
            # Expansion valve is drawn straight in T-s per user request
            plot_ph_ts_line_straight(res_P_yog, res_h_kv, res_P_buh_c, res_h_kv)
            
            # Evaporation processes inside dome follow physical lines
            plot_ph_ts_line_real(res_P_buh_c, res_h_kv, res_P_buh_c, res_h_buh_g)
            plot_ph_ts_line_real(res_P_buh_c, res_h_buh_g, res_P_buh_c, res_h_buh_c)
            
            # Superheating
            plot_ph_ts_line_real(res_P_buh_c, res_h_buh_c, res_P_buh_c, res_h_ak)
            plot_ph_ts_line_real(res_P_buh_c, res_h_ak, res_P_buh_c, res_H1)
            
            # Compressor - User requested straight line
            plot_ph_ts_line_straight(res_P_buh_c, res_H1, res_P_yog, res_h_komp_c)
            
            # Desuperheating, Condensation, and Subcooling physical paths
            try:
                h_sat_v_yog = CP.PropsSI('H', 'P', res_P_yog * 1000.0, 'Q', 1, ref) / 1000.0
                h_sat_l_yog = CP.PropsSI('H', 'P', res_P_yog * 1000.0, 'Q', 0, ref) / 1000.0
            except:
                h_sat_v_yog = None
                h_sat_l_yog = None
    
            path_h = [res_h_komp_c]
            if h_sat_v_yog is not None and res_h_komp_c > h_sat_v_yog > res_h_yog_c:
                path_h.append(h_sat_v_yog)
            if h_sat_l_yog is not None and res_h_komp_c > h_sat_l_yog > res_h_yog_c:
                path_h.append(h_sat_l_yog)
                
            path_h.append(res_h_yog_c)
            
            if h_sat_l_yog is not None and res_h_yog_c > h_sat_l_yog > res_h_kv:
                path_h.append(h_sat_l_yog)
                
            path_h.append(res_h_kv)
            
            # Ensure strict descending enthalpy layout for heat rejection path
            path_h = sorted(list(set(path_h)), reverse=True)
            
            for i in range(len(path_h)-1):
                plot_ph_ts_line_real(res_P_yog, path_h[i], res_P_yog, path_h[i+1])
            
            # Plot and annotate cycle state points
            points = res.get('points', [])
            for pt in points:
                if not pt.get('active', True):
                    continue
                label = pt['label']
                T_val = pt['T']
                P_val = pt['P']
                h_val = pt['h']
                s_val = pt['s']
                
                # Plot marker
                ax_ph.plot(h_val, P_val, 'bo', markersize=5, zorder=5)
                ax_ts.plot(s_val, T_val, 'bo', markersize=5, zorder=5)
                
                # Annotate with offset in points
                offset_x, offset_y = 5, 5
                if label == '1':
                    offset_x, offset_y = -10, 5
                elif label in ["1'", "1''", '2']:
                    offset_x, offset_y = 5, -15
                elif label in ['3', "3'", "3''"]:
                    offset_x, offset_y = -10, 10
                elif label == '4':
                    offset_x, offset_y = -15, -15
                    
                ax_ph.annotate(label, xy=(h_val, P_val), xytext=(offset_x, offset_y),
                               textcoords="offset points", color="blue", fontsize=11, fontweight="bold", zorder=6)
                ax_ts.annotate(label, xy=(s_val, T_val), xytext=(offset_x, offset_y),
                               textcoords="offset points", color="blue", fontsize=11, fontweight="bold", zorder=6)
            
            ax_ph.set_yscale('log')
            ax_ph.set_xlabel('Enthalpy, h (kJ/kg)')
            ax_ph.set_ylabel('Pressure, P (kPa)')
            ax_ph.set_title(f"P-h {'Diyagramı' if is_tr else 'Diagram'} ({ref})")
            ax_ph.grid(True, linestyle=':', alpha=0.6, which='both')
            
            ax_ts.set_xlabel('Entropy, s (kJ/kg-K)')
            ax_ts.set_ylabel('Temperature, T (°C)')
            ax_ts.set_title(f"T-s {'Diyagramı' if is_tr else 'Diagram'} ({ref})")
            ax_ts.grid(True, linestyle=':', alpha=0.6, which='both')

    def draw_graphs(self, ref, res):
        self._draw_diagrams_on_axes(self.ax_ph, self.ax_ts, ref, res, self.current_lang)
        self.canvas_ph.draw()
        self.canvas_ts.draw()

    def _draw_ph_on_ax(self, ax, ref, res, lang):
        """Draw only the P-h diagram on a given axes."""
        dummy_ts = plt.figure(figsize=(1, 1)).add_subplot(111)
        self._draw_diagrams_on_axes(ax, dummy_ts, ref, res, lang)
        plt.close(dummy_ts.figure)

    def _draw_ts_on_ax(self, ax, ref, res, lang):
        """Draw only the T-s diagram on a given axes."""
        dummy_ph = plt.figure(figsize=(1, 1)).add_subplot(111)
        self._draw_diagrams_on_axes(dummy_ph, ax, ref, res, lang)
        plt.close(dummy_ph.figure)

    def show_about(self, event=None):
        import webbrowser
        
        about_win = tk.Toplevel(self.root)
        about_win.title(self.i18n[self.current_lang]['about_title'])
        about_win.geometry("700x480")
        about_win.resizable(False, False)
        
        try:
            for rp in get_resource_paths("icon.ico"):
                if os.path.exists(rp):
                    about_win.iconbitmap(rp)
                    break
        except:
            pass
            
        ttk.Label(about_win, text="STMT", font=('Segoe UI', 20, 'bold'), foreground="#2c3e50").pack(pady=(15, 5))
        ttk.Label(about_win, text=self.i18n[self.current_lang]['sub1'] + "\n(" + self.i18n[self.current_lang]['sub2'] + ")", font=('Segoe UI', 11, 'italic'), justify=tk.CENTER).pack(pady=5)
        
        about_text = self.i18n[self.current_lang]['about_text']
        # The link is the last line in the about_text string
        parts = about_text.rsplit("\n", 2)
        base_text = parts[0]
        link_text = parts[1]
        
        ttk.Label(about_win, text=base_text, font=('Segoe UI', 9), justify=tk.CENTER).pack(pady=10)
        
        link_lbl = ttk.Label(about_win, text=link_text, font=('Segoe UI', 10, 'underline'), foreground="blue", cursor="hand2")
        link_lbl.pack(pady=5)
        link_lbl.bind("<Button-1>", lambda e: webbrowser.open_new(link_text))
        
        ttk.Button(about_win, text="Kapat / Close", command=about_win.destroy).pack(pady=15)

    def show_help(self):
        import webbrowser
        help_file = f"help_{self.current_lang}.html"
        
        # Determine paths
        try:
            base_dir = sys._MEIPASS
        except Exception:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            
        help_path = os.path.join(base_dir, help_file)
        
        # Write generic help file if it doesn't exist
        if not os.path.exists(help_path):
            with open(help_path, 'w', encoding='utf-8') as f:
                if self.current_lang == 'tr':
                    f.write("<html><head><title>STIM Yardım</title></head><body style='font-family:sans-serif; padding:20px;'><h1>STIM Programı Kullanım Kılavuzu</h1><p>Bu program soğutma tesisatı termodinamik modellemelerini gerçekleştirir.</p><ul><li><b>Sol menüden</b> akışkan tipini ve çalışma sıcaklıklarını girin.</li><li>Çap ve ısı transfer verilerini girin. Sıfır ('0') girilen değerler hesaplama hatalarını önlemek adına '0.00001' olarak işlenir.</li><li>Çözümle butonuna basarak P-h ve T-s diyagramlarını görebilirsiniz.</li></ul></body></html>")
                else:
                    f.write("<html><head><title>STIM Help</title></head><body style='font-family:sans-serif; padding:20px;'><h1>STIM Software Manual</h1><p>This software performs thermodynamic modeling of cooling systems.</p><ul><li>Select the refrigerant and operating temperatures from the <b>left menu</b>.</li><li>Enter diameter and heat transfer parameters. Entering zero ('0') will automatically use '0.00001' to prevent calculation errors.</li><li>Click the solve button to view P-h and T-s diagrams.</li></ul></body></html>")

        webbrowser.open(f"file:///{help_path.replace(chr(92), '/')}")

    def generate_report(self):
        if not self.last_res:
            messagebox.showwarning(
                "Uyarı" if self.current_lang == 'tr' else "Warning",
                "Lütfen önce çözümleme yapın." if self.current_lang == 'tr' else "Please solve before generating report."
            )
            return

        from tkinter import filedialog
        from matplotlib.backends.backend_pdf import PdfPages
        import datetime

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Raporu Kaydet" if self.current_lang == 'tr' else "Save Report"
        )
        if not file_path:
            return

        try:
            texts  = self.i18n[self.current_lang]
            res    = self.last_res
            inputs = self.last_inputs
            is_tr  = (self.current_lang == 'tr')
            is_cascade = (res.get('cycle_type') == 'Kaskad')
            ref_fluid  = inputs.get('SoA_A', inputs.get('SoA', 'R134a')) if is_cascade else inputs.get('SoA', 'R134a')
            now_str    = datetime.datetime.now().strftime("%d.%m.%Y  %H:%M")

            # ── colour tokens ────────────────────────────────────────────
            C_NAV   = '#1a3a5c'
            C_BLUE  = '#2e86c1'
            C_LIGHT = '#eaf4fb'
            C_WHITE = '#ffffff'
            C_TEXT  = '#1c2833'
            C_MUTED = '#566573'

            # ── reusable: page header / footer ───────────────────────────
            def decorate(fig, title):
                fig.patch.set_facecolor('white')
                # banner
                ax_b = fig.add_axes([0, 0.966, 1, 0.034])
                ax_b.set_facecolor(C_NAV); ax_b.axis('off')
                fig.text(0.5, 0.983, title, ha='center', va='center',
                         fontsize=13, fontweight='bold', color='white',
                         transform=fig.transFigure)
                # accent stripe
                ax_s = fig.add_axes([0, 0.948, 1, 0.018])
                ax_s.set_facecolor(C_BLUE); ax_s.axis('off')
                fig.text(0.97, 0.956, now_str, ha='right', va='center',
                         fontsize=7, color='white', transform=fig.transFigure)
                # footer
                ax_f = fig.add_axes([0, 0, 1, 0.018])
                ax_f.set_facecolor(C_NAV); ax_f.axis('off')
                fig.text(0.5, 0.009, "STMT — Soğutma Tesisatı Modelleme ve Tasarım",
                         ha='center', va='center', fontsize=7, color='white',
                         transform=fig.transFigure)

            # ── reusable: key-value rows ──────────────────────────────────
            def kv_table(ax, rows, title=None):
                """Draw key-value rows with zebra stripe inside ax."""
                ax.axis('off')
                ax.set_xlim(0, 1); ax.set_ylim(0, 1)
                y = 0.98
                if title:
                    ax.text(0, y, title, transform=ax.transAxes, fontsize=9.5,
                            fontweight='bold', color=C_NAV, va='top')
                    y -= 0.06
                rh = min(0.068, (y - 0.01) / max(len(rows), 1))
                for ri, row in enumerate(rows):
                    lbl, val = row[0], row[1]
                    highlight = (len(row) > 2 and row[2])
                    face = C_BLUE if highlight else (C_LIGHT if ri % 2 == 0 else C_WHITE)
                    ax.add_patch(plt.Rectangle((0, y - rh), 1, rh,
                        transform=ax.transAxes, facecolor=face,
                        edgecolor='#d5dbdb', linewidth=0.3, clip_on=False))
                    lc = 'white' if highlight else C_MUTED
                    vc = 'white' if highlight else C_TEXT
                    fw = 'bold' if highlight else 'normal'
                    fs = 9 if highlight else 8
                    ax.text(0.015, y - rh / 2, lbl, transform=ax.transAxes,
                            fontsize=8, color=lc, va='center', clip_on=False)
                    ax.text(0.985, y - rh / 2, str(val), transform=ax.transAxes,
                            fontsize=fs, color=vc, fontweight=fw,
                            ha='right', va='center', clip_on=False)
                    y -= rh
                # border
                total = 0.98 - (0.06 if title else 0) - y
                ax.add_patch(plt.Rectangle((0, y), 1, total,
                    transform=ax.transAxes, fill=False,
                    edgecolor=C_BLUE, linewidth=0.8, clip_on=False))

            # ── reusable: full state table ───────────────────────────────
            def state_table(ax, pts, is_tr_lang):
                ax.axis('off')
                ax.set_xlim(0, 1); ax.set_ylim(0, 1)
                hdrs  = ['#',
                         'Açıklama' if is_tr_lang else 'Description',
                         'T [°C]', 'P [kPa]', 'P [bar]', 'h [kJ/kg]', 's [kJ/kgK]']
                wids  = [0.05, 0.35, 0.10, 0.11, 0.10, 0.145, 0.145]
                xs    = [sum(wids[:i]) for i in range(len(wids))]
                rh, hh = 0.072, 0.082
                y = 0.97

                # header row
                ax.add_patch(plt.Rectangle((0, y - hh), 1, hh, transform=ax.transAxes,
                    facecolor=C_NAV, clip_on=False))
                for h, x, w in zip(hdrs, xs, wids):
                    ax.text(x + w / 2, y - hh / 2, h, transform=ax.transAxes,
                            fontsize=8.5, fontweight='bold', color='white',
                            ha='center', va='center', clip_on=False)
                y -= hh

                for ri, pt in enumerate(pts):
                    desc = pt.get('desc_tr' if is_tr_lang else 'desc_en', '')
                    vals = [pt['label'], desc,
                            f"{pt['T']:.2f}", f"{pt['P']:.1f}",
                            f"{pt['P']/100:.2f}", f"{pt['h']:.2f}", f"{pt['s']:.4f}"]
                    face = C_LIGHT if ri % 2 == 0 else C_WHITE
                    ax.add_patch(plt.Rectangle((0, y - rh), 1, rh, transform=ax.transAxes,
                        facecolor=face, edgecolor='#d5dbdb', linewidth=0.3, clip_on=False))
                    for v, x, w in zip(vals, xs, wids):
                        ax.text(x + w / 2, y - rh / 2, str(v), transform=ax.transAxes,
                                fontsize=8, color=C_TEXT, ha='center', va='center', clip_on=False)
                    y -= rh

                total_h = 0.97 - y
                ax.add_patch(plt.Rectangle((0, y), 1, total_h, transform=ax.transAxes,
                    fill=False, edgecolor=C_BLUE, linewidth=0.9, clip_on=False))

            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            #  PAGE 1 — Inputs  |  Results  +  State Points Table
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            fig1 = plt.figure(figsize=(8.27, 11.69))
            decorate(fig1, texts['title'])

            ax_inp = fig1.add_axes([0.05, 0.65, 0.90, 0.29])
            ax_res = fig1.add_axes([0.05, 0.36, 0.90, 0.24])

            # ── input rows ───────────────────────────────────────────────
            if is_cascade:
                inp_rows = [
                    (texts['cycle_type_lbl'].rstrip(':'), inputs.get('cycle_type', 'Kaskad')),
                    (texts['soa_high_lbl'].rstrip(':'),   inputs['SoA_A']),
                    (texts['soa_low_lbl'].rstrip(':'),    inputs['SoA_B']),
                    (texts['q_buh'].rstrip(':'),          f"{inputs['Q_buh']:.2f} kW"),
                    (texts['t_buh'].rstrip(':'),          f"{inputs['T_buh']:.2f} °C"),
                    (texts['t_yog'].rstrip(':'),          f"{inputs['T_yog']:.2f} °C"),
                    (texts['t_ara_lbl'].rstrip(':'),      f"{inputs['T_ara_yog']:.2f} °C"),
                    (texts['dt_hx_lbl'].rstrip(':'),      f"{inputs['dT_hx']:.2f} °C"),
                    (texts['dt_ak_A_lbl'].rstrip(':'),    f"{inputs['dT_ak_A']:.4f} °C"),
                    (texts['dt_as_A_lbl'].rstrip(':'),    f"{inputs['dT_as_A']:.4f} °C"),
                    (texts['dt_ak_B_lbl'].rstrip(':'),    f"{inputs['dT_ak_B']:.4f} °C"),
                    (texts['dt_as_B_lbl'].rstrip(':'),    f"{inputs['dT_as_B']:.4f} °C"),
                    (texts['eta_A_lbl'].rstrip(':'),      f"{inputs['eta_komp_A']:.4f}"),
                    (texts['eta_B_lbl'].rstrip(':'),      f"{inputs['eta_komp_B']:.4f}"),
                    (texts['comp_A_lbl'].rstrip(':'),     texts['comp_models'][int(inputs.get('comp_model_A', 2)) - 1]),
                    (texts['comp_B_lbl'].rstrip(':'),     texts['comp_models'][int(inputs.get('comp_model_B', 2)) - 1]),
                ]
            else:
                ihx_txt = texts['ihx_options'][1] if inputs['ihx_enabled'] else texts['ihx_options'][0]
                inp_rows = [
                    (texts['ref_label'].rstrip(':'),    inputs['SoA']),
                    (texts['q_buh'].rstrip(':'),        f"{inputs['Q_buh']:.2f} kW"),
                    (texts['t_buh'].rstrip(':'),        f"{inputs['T_buh']:.2f} °C"),
                    (texts['t_yog'].rstrip(':'),        f"{inputs['T_yog']:.2f} °C"),
                    (texts['dt_ak'].rstrip(':'),        f"{inputs['dT_ak']:.4f} °C"),
                    (texts['dt_as'].rstrip(':'),        f"{inputs['dT_as']:.4f} °C"),
                    (texts['eta'].rstrip(':'),          f"{inputs['eta_komp']:.4f}"),
                    (texts['comp_label'].rstrip(':'),   texts['comp_models'][int(inputs['comp_model']) - 1]),
                    (texts['ihx_label'].rstrip(':'),    ihx_txt),
                ]
                if inputs['ihx_enabled']:
                    inp_rows += [
                        (texts['dt_as_ihx'].rstrip(':'), f"{inputs['dT_as_IHX']:.4f} °C"),
                        (texts['hl'].rstrip(':'),        f"{inputs['h_l']:.4f}"),
                    ]

            kv_table(ax_inp, inp_rows, title="Girdiler" if is_tr else "Inputs")

            # ── result rows ──────────────────────────────────────────────
            if is_cascade:
                res_rows = [
                    ("P_evap  [kPa / bar]",  f"{res['P_buh_c']:.1f}  /  {res['P_buh_c']/100:.2f}"),
                    ("P_cond  [kPa / bar]",  f"{res['P_yog']:.1f}  /  {res['P_yog']/100:.2f}"),
                    ("P_cond_B  [kPa]",      f"{res['P_mid_B']:.1f}"),
                    ("P_evap_A  [kPa]",      f"{res['P_mid_A']:.1f}"),
                    ("ṁ_B  [kg/s]",          f"{res['mdot_B']:.4f}"),
                    ("ṁ_A  [kg/s]",          f"{res['mdot_A']:.4f}"),
                    (("Komp. A" if is_tr else "Comp. A") + "  [kW]", f"{res['W_comp_A_kw']:.3f}"),
                    (("Komp. B" if is_tr else "Comp. B") + "  [kW]", f"{res['W_comp_B_kw']:.3f}"),
                    (("Toplam Güç" if is_tr else "Total Power") + "  [kW]", f"{res['W_net_kw']:.3f}"),
                    ("STK / COP",            f"{res['EER_p']:.3f}", True),
                ]
            else:
                q_yog = res['mdot'] * (res['h_komp_c'] - res['h_yog_c'])
                res_rows = [
                    ("P_evap  [kPa / bar]",    f"{res['P_buh_c']:.1f}  /  {res['P_buh_c']/100:.2f}"),
                    ("P_cond  [kPa / bar]",    f"{res['P_yog']:.1f}  /  {res['P_yog']/100:.2f}"),
                    ("ṁ  [kg/s]",              f"{res['mdot']:.4f}"),
                    (("Özgül W_k" if is_tr else "Spec. W_comp") + "  [kJ/kg]", f"{res['W_comp_p']:.3f}"),
                    (("Komp. Gücü" if is_tr else "Comp. Power") + "  [kW]", f"{res['mdot'] * res['W_comp_p']:.3f}"),
                    ("q_yog  [kW]",            f"{q_yog:.3f}"),
                    (("Özgül q_buh" if is_tr else "Spec. q_evap") + "  [kJ/kg]", f"{res['Q_buh']:.3f}"),
                    ("STK / COP",              f"{res['EER_p']:.3f}", True),
                ]

            kv_table(ax_res, res_rows, title="Sonuçlar" if is_tr else "Results")

            # ── state points table ────────────────────────────────────────
            ax_tbl = fig1.add_axes([0.05, 0.04, 0.90, 0.27])
            ax_tbl.text(0, 1.03,
                        "Termodinamik Durum Noktaları" if is_tr else "Thermodynamic State Points",
                        transform=ax_tbl.transAxes, fontsize=9.5, fontweight='bold', color=C_NAV)
            pts_active = [p for p in res.get('points', []) if p.get('active', True)]
            state_table(ax_tbl, pts_active, is_tr)

            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            #  PAGE 2 — P-h and T-s Diagrams (two graphs on one page)
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            fig2 = plt.figure(figsize=(8.27, 11.69))
            decorate(fig2, ("P-h ve T-s Diyagramları" if is_tr else "P-h and T-s Diagrams") + f"  —  {ref_fluid}")
            ax_ph = fig2.add_axes([0.12, 0.54, 0.78, 0.36])
            ax_ts = fig2.add_axes([0.12, 0.08, 0.78, 0.36])
            self._draw_diagrams_on_axes(ax_ph, ax_ts, ref_fluid, res, self.current_lang)

            # ── write PDF ────────────────────────────────────────────────
            with PdfPages(file_path) as pdf:
                pdf.savefig(fig1, bbox_inches='tight')
                pdf.savefig(fig2, bbox_inches='tight')

            plt.close(fig1); plt.close(fig2)

            messagebox.showinfo(
                "Başarılı" if is_tr else "Success",
                ("Rapor başarıyla kaydedildi. (2 sayfa)" if is_tr
                 else "Report saved successfully. (2 pages)")
            )

        except Exception as e:
            import traceback
            messagebox.showerror(
                "Hata" if self.current_lang == 'tr' else "Error",
                f"Rapor hatası:\n{str(e)}\n\n{traceback.format_exc()[:500]}"
            )



if __name__ == "__main__":
    root = tk.Tk()
    app = STIMApp(root)
    # Set icon if exists
    try:
        for rp in get_resource_paths("icon.ico"):
            if os.path.exists(rp):
                root.iconbitmap(rp)
                break
    except:
        pass
        
    def on_closing():
        try:
            root.quit()
        except:
            pass
        root.destroy()
        sys.exit(0)
        
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()