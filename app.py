from dash import Dash, html, dcc, callback, Output, Input
import pandas as pd
import plotly.express as px
import dash_bootstrap_components as dbc
import dash_ag_grid as dag
from collections import Counter
from itertools import combinations
from math import log2
import os

######################
## CARREGA OS DADOS ##
######################

df_contorno_artista=pd.read_csv("https://raw.githubusercontent.com/ProjetoMPB/mpb-corpus/refs/tags/v1.1/dataset_aggregated/contour_rhythm.csv",keep_default_na=False)
df_harmonia_artista=pd.read_csv("https://raw.githubusercontent.com/ProjetoMPB/mpb-corpus/refs/tags/v1.1/dataset_aggregated/harmony.csv")
df_nota_fun_artista=pd.read_csv('https://raw.githubusercontent.com/ProjetoMPB/mpb-corpus/refs/tags/v1.1/dataset_aggregated/note_function.csv')

df_contorno_grupo=pd.read_csv("control_contour_rhythm.csv", keep_default_na=False)
df_harmonia_grupo=pd.read_csv("control_harmony.csv")
df_nota_fun_grupo=pd.read_csv("control_note_function.csv")
df_contorno=pd.concat([df_contorno_artista, df_contorno_grupo], ignore_index=True)
df_harmonia=pd.concat([df_harmonia_artista, df_harmonia_grupo], ignore_index=True)
df_nota_fun=pd.concat([df_nota_fun_artista, df_nota_fun_grupo], ignore_index=True)
arts_dict={'João Bosco': 'BOSCO',
                           'Caetano Veloso': 'CAETANO',
                           'Chico Buarque': 'CHICO',
                           'Djavan': 'DJAVAN',
                           'Edu Lobo': 'EDU',
                           'Gilberto Gil': 'GIL',
                           'Tom Jobim': 'JOBIM',
                           'Ivan Lins': 'LINS',
                           'Milton Nascimento': 'MILTON',
                           'Rita Lee': 'RITA', 
                           'Samba': 'SAMBA',
                           'Choro': 'CHORO',
                           'Jazz': 'JAZZ'}

#################################################################################
## CALCULA ENTROPIA, COMPLEXIDADE DE LÓPEZ-RUIZ E DIVERGÊNCIA DE JENSEN-SHANON ##
#################################################################################
#Definindo classes funcionais.
func_cat_to_func_class = {
    "I": "DIA",
    "II": "DIA",
    "III": "DIA",
    "IV": "DIA",
    "V": "DIA",
    "VI": "DIA",
    "VII": "DIA",
    "V/II": "PRE",
    "V/III": "PRE",
    "V/IV": "PRE",
    "V/V": "PRE",
    "V/VI": "PRE",
    "II__X": "PRE",
    "SubV": "PRE",
    "SubV/II": "PRE",
    "SubV/III": "PRE",
    "SubV/IV": "PRE",
    "SubV/V": "PRE",
    "SubV/VI": "PRE",
    "V°": "PRE",
    "V°/II": "PRE",
    "V°/III": "PRE",
    "V°/IV": "PRE",
    "V°/V": "PRE",
    "V°/VI": "PRE",
    "bIII°": "PRE",
    "bVII°": "PRE",
    "IV° [pass]": "PRE",
    "I°": "PRE",
    "IV° [aux]": "PRE",
    "VIIm7": "EC1",
    "#IVm7(b5)": "EC1",
    "IIIm7(b5)": "EC1",
    "Vm7": "EC1",
    "bVII7M": "EC1",
    "Im7": "EC1",
    "IV7": "EC1",
    "bIII7M": "EC1",
    "IVm7": "EC1",
    "IIm7(b5)": "EC1",
    "bVI7M": "EC1",
    "bVII7": "EC1",
    "bII7M": "EC1",
    "IIIM7": "EC2",
    "bVM7": "EC2",
    "VIM7": "EC2",
    "bVIIm7": "EC2",
    "bVIm7": "EC2",
    "bIIm7": "EC2",
    "bIIIm7": "EC2",
    "Np/II": "NPS",
    "Np/III": "NPS",
    "Np/IV": "NPS",
    "Np/V": "NPS",
    "Np/VI": "NPS",
    "aNP": "aPRE",
    "aNP/II": "aPRE",
    "aNP/III": "aPRE",
    "aNP/IV": "aPRE",
    "aNP/V": "aPRE",
    "aNP/VI": "aPRE",
    "aSubV": "aPRE",
    "aSubV/II": "aPRE",
    "aSubV/III": "aPRE",
    "aSubV/IV": "aPRE",
    "aSubV/V": "aPRE",
    "aSubV/VI": "aPRE",
    "V/bII": "DT",
    "V/bIII": "DT",
    "V/bVI": "DT",
    "V/bVII": "DT",
    "?": "ind"
}

df_harmonia["functional_class"] = df_harmonia["functional_category"].map(func_cat_to_func_class)

unmapped = df_harmonia.loc[df_harmonia["functional_class"].isna(), "functional_category"].unique()
assert len(unmapped) == 0, f"Categories not in the mapping: {unmapped}"
#Vamos salvar os resultados aqui
all_probs = {"melodic_contour": {}, "melodic_rhythm": {}, "chord_symbol": {},
             "functional_category": {}, "functional_class": {}, "note_function": {}}

metrics = {}
#Fazemos um loop para cada parâmetro.
for artist, group in df_contorno.groupby("corpus_id"):
    c_dict = Counter("".join(group["c_word"]))
    r_dict = Counter("".join(group["r_word"]))

    c_total = sum(c_dict.values()) 
    r_total = sum(r_dict.values())

    c_probs = {letter: n / c_total for letter, n in c_dict.items()}
    r_probs = {letter: n / r_total for letter, n in r_dict.items()}

    c_entropy = -sum(p * log2(p) for p in c_probs.values())
    r_entropy = -sum(p * log2(p) for p in r_probs.values())

    all_c = 7
    all_r = 26

    c_entropy_normalized = c_entropy/ log2(all_c)
    r_entropy_normalized = r_entropy/ log2(all_r)

    c_unbalance = sum(p ** 2 for p in c_probs.values()) - 1 / all_c
    r_unbalance = sum(p ** 2 for p in r_probs.values()) - 1 / all_r

    lr_complexity_c = c_entropy_normalized * c_unbalance
    lr_complexity_r = r_entropy_normalized * r_unbalance

    all_probs["melodic_contour"][artist] = c_probs
    all_probs["melodic_rhythm"][artist] = r_probs

    metrics[artist] = {
        "contour_entropy": c_entropy_normalized,
        "contour_complexity": lr_complexity_c,
        "rhythm_entropy": r_entropy_normalized,
        "rhythm_complexity": lr_complexity_r,
    }

for artist, group in df_harmonia.groupby("corpus_id"):
    symbol_dict = Counter(group["chord_symbol"])
    func_dict = Counter(group["functional_category"])
    class_dict = Counter(group["functional_class"])

    symbol_total = sum(symbol_dict.values())
    func_total = sum(func_dict.values())
    class_total = sum(class_dict.values())

    symbol_probs = {k: n / symbol_total for k, n in symbol_dict.items()}
    func_probs = {k: n / func_total for k, n in func_dict.items()}
    class_probs = {k: n / class_total for k, n in class_dict.items()}

    symbol_entropy = -sum(p * log2(p) for p in symbol_probs.values())
    func_entropy = -sum(p * log2(p) for p in func_probs.values())
    class_entropy = -sum(p * log2(p) for p in class_probs.values())

    all_symbol = df_harmonia["chord_symbol"].nunique()
    all_func = df_harmonia["functional_category"].nunique()
    all_class = 8

    symbol_entropy_normalized = symbol_entropy/ log2(all_symbol)
    func_entropy_normalized = func_entropy/ log2(all_func)
    class_entropy_normalized = class_entropy / log2(all_class)
    
    symbol_unbalance = sum(p ** 2 for p in symbol_probs.values()) - 1 / all_symbol
    func_unbalance = sum(p ** 2 for p in func_probs.values()) - 1 / all_func
    class_unbalance = sum(p ** 2 for p in class_probs.values()) - 1 / all_class

    lr_complexity_symbol = symbol_entropy_normalized * symbol_unbalance
    lr_complexity_func = func_entropy_normalized * func_unbalance
    lr_complexity_class = class_entropy_normalized * class_unbalance

    all_probs["chord_symbol"][artist] = symbol_probs
    all_probs["functional_category"][artist] = func_probs
    all_probs["functional_class"][artist] = class_probs

    metrics[artist].update({
        "symbol_entropy": symbol_entropy_normalized,
        "symbol_complexity": lr_complexity_symbol,
        "func_entropy": func_entropy_normalized,
        "func_complexity": lr_complexity_func,
        "class_entropy": class_entropy_normalized,
        "class_complexity": lr_complexity_class,
    })

for artist, group in df_nota_fun.groupby("corpus_id"):
    nf_dict = Counter(group["note_function"])
    nf_total = sum(nf_dict.values()) 
    all_nf = df_nota_fun["note_function"].nunique()             
    nf_probs = {k: n / nf_total for k, n in nf_dict.items()}
    nf_entropy = -sum(p * log2(p) for p in nf_probs.values())
    nf_entropy_normalized = nf_entropy/ log2(all_nf)
    nf_unbalance = sum(p ** 2 for p in nf_probs.values()) - 1 / all_nf
    lr_complexity_nf = nf_entropy_normalized * nf_unbalance

    all_probs["note_function"][artist] = nf_probs

    metrics[artist].update({
        "nf_entropy": nf_entropy_normalized,
        "nf_complexity": lr_complexity_nf,
    })
#Definimos uma função que calcula a divergência de jensen-shanon.
def jsd(p, q):
    total = 0
    for k in p.keys() | q.keys():      
        a, b = p.get(k, 0), q.get(k, 0)
        m = (a + b) / 2
        if a > 0:
            total += 0.5 * a * log2(a / m)
        if b > 0:
            total += 0.5 * b * log2(b / m)
    return total

rows = []
for a, b in combinations(sorted(all_probs["melodic_contour"]), 2):
    row = {"pair": f"{a} - {b}"}
    for parameter, artists in all_probs.items():
        row[parameter] = jsd(artists[a], artists[b])
    rows.append(row)

df_jsd = pd.DataFrame(rows).set_index("pair")

df_metrics = pd.DataFrame.from_dict(metrics, orient="index")
df_metrics = df_metrics.rename_axis("corpus_id").reset_index()

##############
## IDIOMAS  ##
##############
# Chaves neutras dos parametros: o value do dropdown NAO e mais o rotulo em
# portugues, para que a troca de idioma nao quebre as comparacoes em gera_graficos.
PARAMETROS = ['c_letras', 'r_letras', 'bi_c', 'bi_r', 'perfil',
              'acordes', 'cat_func', 'classes_func', 'nota_func', 'teia',
              'entropia', 'jsd']

# parametro do dropdown -> (prefixo em df_metrics, coluna em df_jsd)
METRICAS_PAR = {'c_letras': ('contour', 'melodic_contour'),
                'r_letras': ('rhythm', 'melodic_rhythm'),
                'acordes': ('symbol', 'chord_symbol'),
                'cat_func': ('func', 'functional_category'),
                'classes_func': ('class', 'functional_class'),
                'nota_func': ('nf', 'note_function')}

TEXTOS = {
'pt': {
    'titulo': 'Dashboard do projeto MPB',
    'info': 'Entenda a base de dados acessando',
    'sel_par': 'Selecione o parâmetro',
    'sel_art': 'Selecione os artistas',
    'sel_mus': 'Selecione as músicas',
    'placeholder_par': 'Selecione...',
    'placeholder_art': 'Selecione...',
    'placeholder_mus': 'Selecione...',
    'drop_labels': {'select_all': 'Selecionar todos',
                    'deselect_all': 'Limpar a seleção',
                    'selected_count': '{num_selected} itens selecionados',
                    'search': 'Procurar'},
    'par': {'c_letras': 'c-letras',
            'r_letras': 'r-letras',
            'bi_c': 'Bigramas de c-letras',
            'bi_r': 'Bigramas de r-letras',
            'perfil': 'Perfil métrico',
            'acordes': 'Tipos acordais',
            'cat_func': 'Categorias funcionais',
            'classes_func': 'Classes funcionais',
            'nota_func': 'Nota-função',
            'teia': 'Teia de notas-função',
            'entropia': 'Entropia e complexidade de López-Ruiz',
            'jsd': 'Divergência de Jensen-Shannon'},
    'info_acordes_1': 'Aqui "*" representa uma fundamental genérica.',
    'info_acordes_2': ('Pela grande quantidade de tipos acordais diferentes, mostramos aqui '
                       'os 20 mais recorrentes nos repertórios selecionados.'),
    'info_cat_func': ('Pela grande quantidade de categorias funcionais diferentes, mostramos '
                      'aqui as 20 mais recorrentes nos repertórios selecionados.'),
    'info_bi': ('Pela grande quantidade de bigramas diferentes, mostramos aqui os 20 mais '
                'recorrentes nos repertórios selecionados.'),
    'eixo_y': 'Porcentagem de uso',
    'eixo_x': {'c_letras': 'c-letra',
               'r_letras': 'r-letra',
               'bi_c': 'Bigrama de c-letras',
               'bi_r': 'Bigrama de r-letras',
               'perfil': 'Ponto de ataque',
               'acordes': 'Tipo acordal',
               'cat_func': 'Categoria funcional',
               'classes_func': 'Classe funcional',
               'nota_func': 'Função da nota'},
    'h_artista': 'Artista',
    'h_musica': 'Música',
    'h_pct': 'Percentual de uso',
    'h_contagem': 'Contagem de uso',
    'h_desc_c': 'Descrição da c-letra',
    'h_desc_bi_c': 'Descrição do bigrama de c-letras',
    'h_ataques': 'Pontos de ataque',
    'h_desc_classe': 'Descrição da classe',
    'h_nota_fun': 'Função da nota em relação ao acorde subjacente',
    'h_grau': 'Grau escalar',
    'h_nota_funcao': 'Nota-função',
    'h_entropia': 'Entropia normalizada',
    'h_complexidade': 'LR_complexidade',
    'h_par': 'Par de artistas',
    'colorbar': 'Porcentagem de ocorrência',
    'c_desc': {'u': 'Uníssono',
               'p': 'Passo descendente',
               'P': 'Passo ascendente',
               'a': 'Arpejo descendente',
               'A': 'Arpejo ascendente',
               's': 'Salto descendente',
               'S': 'Salto ascendente'},
    'seguido': 'seguido de',
    'classes': {'DIA': 'Diatônico',
                'PRE': 'Preparador',
                'EC1': 'Empréstimo cromático de 1a ordem',
                'EC2': 'Empréstimo cromático de 2a ordem',
                'NPS': 'Napolitano secundário',
                'DT': 'Dominante terciário',
                'aPRE': 'Anti-preparador',
                'ind': 'Classe indeterminada'},
    'notas_fun': {'x': 'Inflexão',
                  '1': 'Fundamental', '3': 'Terça', '5': 'Quinta',
                  '6': 'Sexta', '7': 'Sétima',
                  '9': 'Nona', '11': 'Décima primeira',
                  '13': 'Décima terceira', '14': 'Décima quarta',
                  'b9/#9': 'Nona alterada',
                  '#11': 'Décima primeira aumentada', 'b13': 'Décima terceira menor'},
    'teia_grupos': {'inflexao': 'Inflexão',
                    'triadicas': 'Notas triádicas (1,3 e 5)',
                    'setima_sexta': 'Sétima/Sexta (6 e 7)',
                    'tensao': 'Tensão simples (9, 11, 13 e 14)',
                    'tensao_alt': 'Tensão alterada (b9/#9, #11 e b13)'},
    },
'en': {
    'titulo': 'MPB project dashboard',
    'info': 'To understand the dataset please visit',
    'sel_par': 'Select the parameter',
    'sel_art': 'Select the artists',
    'sel_mus': 'Select the songs',
    'placeholder_par': 'Select...',
    'placeholder_art': 'Select...',
    'placeholder_mus': 'Select...',
    'drop_labels': {'select_all': 'Select all',
                    'deselect_all': 'Clear selection',
                    'search': 'Search'},
    'par': {'c_letras': 'c-letters',
            'r_letras': 'r-letters',
            'bi_c': 'c-letter bigrams',
            'bi_r': 'r-letter bigrams',
            'perfil': 'Metric profile',
            'acordes': 'Chord types',
            'cat_func': 'Functional categories',
            'classes_func': 'Functional classes',
            'nota_func': 'Note-function',
            'teia': 'Note-function web',
            'entropia': 'Entropy and López-Ruiz complexity',
            'jsd': 'Jensen-Shannon divergence'},
    'info_acordes_1': 'Here "*" stands for a generic root.',
    'info_acordes_2': ('Given the large number of different chord types, we show here the 20 '
                       'most recurrent ones in the selected repertoires.'),
    'info_cat_func': ('Given the large number of different functional categories, we show here '
                      'the 20 most recurrent ones in the selected repertoires.'),
    'info_bi': ('Given the large number of different bigrams, we show here the 20 most '
                'recurrent ones in the selected repertoires.'),
    'eixo_y': 'Usage percentage',
    'eixo_x': {'c_letras': 'c-letter',
               'r_letras': 'r-letter',
               'bi_c': 'c-letter bigram',
               'bi_r': 'r-letter bigram',
               'perfil': 'Attack point',
               'acordes': 'Chord type',
               'cat_func': 'Functional category',
               'classes_func': 'Functional class',
               'nota_func': 'Note function'},
    'h_artista': 'Artist',
    'h_musica': 'Song',
    'h_pct': 'Usage percentage',
    'h_contagem': 'Usage count',
    'h_desc_c': 'c-letter description',
    'h_desc_bi_c': 'c-letter bigram description',
    'h_ataques': 'Attack points',
    'h_desc_classe': 'Class description',
    'h_nota_fun': 'Note function relative to the underlying chord',
    'h_grau': 'Scale degree',
    'h_nota_funcao': 'Note-function',
    'h_entropia': 'Normalized entropy',
    'h_complexidade': 'LR_complexity',
    'h_par': 'Artist pair',
    'colorbar': 'Percentage of occurrence',
    'c_desc': {'u': 'Unison',
               'p': 'Descending step',
               'P': 'Ascending step',
               'a': 'Descending skip',
               'A': 'Ascending skip',
               's': 'Descending leap',
               'S': 'Ascending leap'},
    'seguido': 'followed by',
    'classes': {'DIA': 'Diatonic',
                'PRE': 'Preparer',
                'EC1': 'First-order chromatic borrowing',
                'EC2': 'Second-order chromatic borrowing',
                'NPS': 'Secondary Neapolitan',
                'DT': 'Tertiary dominant',
                'aPRE': 'Anti-preparer',
                'ind': 'Indeterminate class'},
    'notas_fun': {'x': 'Inflection',
                  '1': 'Root', '3': 'Third', '5': 'Fifth',
                  '6': 'Sixth', '7': 'Seventh',
                  '9': 'Ninth', '11': 'Eleventh',
                  '13': 'Thirteenth', '14': 'Fourteenth',
                  'b9/#9': 'Altered ninth',
                  '#11': 'Augmented eleventh', 'b13': 'Minor thirteenth'},
    'teia_grupos': {'inflexao': 'Inflection',
                    'triadicas': 'Triadic notes (1, 3 and 5)',
                    'setima_sexta': 'Seventh/Sixth (6 and 7)',
                    'tensao': 'Simple tension (9, 11, 13 and 14)',
                    'tensao_alt': 'Altered tension (b9/#9, #11 and b13)'},
    },
}

# Usados nos dois idiomas: a chave da nota-funcao aponta para o grupo da teia
NF_PARA_GRUPO = {'x': 'inflexao',
                 '1': 'triadicas', '3': 'triadicas', '5': 'triadicas',
                 '6': 'setima_sexta', '7': 'setima_sexta',
                 '9': 'tensao', '11': 'tensao', '13': 'tensao', '14': 'tensao',
                 'b9/#9': 'tensao_alt', '#11': 'tensao_alt', 'b13': 'tensao_alt'}

############################
## INICIALIZA O DASHBOARD ##
############################

app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP],
            title="Music Analysis Dashboard",
            meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1.0"},
    ])

server = app.server

###############
## DASHBOARD ##
###############

app.layout = dbc.Container([
    dbc.Row([
        dbc.Col(dcc.RadioItems(id="radio-idioma",
                               options=[{"label": " English", "value": "en"},
                                        {"label": " Português", "value": "pt"}],
                               value="en",
                               inline=True,
                               inputClassName="me-1",
                               labelClassName="me-3",
                               className="text-end mb-2"), width=12)
    ]),

    dbc.Row([
        dbc.Col(html.H1(id="titulo",
                        className="text-center fs-1, mb-4"), width=12)
    ]),

    dbc.Row([
        dbc.Col(html.H6([html.Span(id="titulo-info"),
                        html.Br(),
                        html.A(
                        "projetompb.com.br",
                        href="https://projetompb.com.br/",
                        style={
                            "color": "blue",
                            "textDecoration": "none"
                        }
                    )],
                    className="text-center fs-1, mb-4"), width=12)
    ]),

    dbc.Row([
        dbc.Col(html.H3(id="label-par",  className="text-center fs-1, mb-4"),
                          width={"size": 12, "offset": 0, "order": 1})
    ]),

    dbc.Row([
        dbc.Col(dcc.Dropdown(id="dropdown-par", options=[], className="mb-4"),
            width={"size": 4, "offset": 4, "order": 1})
            ]),
            
    dbc.Row([
        dbc.Col(
            html.Div(id="info")
            )
    ]),        

    html.Div(id="artistas-ext", children=[
    dbc.Row([
        dbc.Col(html.H4(id="label-art",  className="text-center fs-1, mb-4"),
                          width={"size": 12, "offset": 0, "order": 1})
    ]),

    dbc.Row([
        dbc.Col(dcc.Dropdown(id="dropdown-art", multi= True,  options= [{"label": 'João Bosco', "value": 'BOSCO'},
                                                                        {"label": 'Caetano Veloso', "value": 'CAETANO'},
                                                                        {"label": 'Chico Buarque', "value": 'CHICO'},
                                                                        {"label": 'Djavan', "value": 'DJAVAN'},
                                                                        {"label": 'Edu Lobo', "value": 'EDU'},
                                                                        {"label": 'Gilberto Gil', "value": 'GIL'},
                                                                        {"label": 'Tom Jobim', "value": 'JOBIM'},
                                                                        {"label": 'Ivan Lins', "value": 'LINS'},
                                                                        {"label": 'Milton Nascimento', "value": 'MILTON'},
                                                                        {"label": 'Rita Lee', "value": 'RITA'},
                                                                        {"label": 'Samba', "value": 'SAMBA'},
                                                                        {"label": 'Choro', "value": 'CHORO'},
                                                                        {"label": 'Jazz ', "value": 'JAZZ'},
                                                                        ]),
            width={"size": 12, "offset": 0, "order": 1}, className="mb-4")
    ])
    ], style={"display": "none"}),

    dbc.Row([
        dbc.Col(html.Div(id="dropdown-ext",children=[
            html.H5(id="label-mus", className="text-center fs-1, mb-4"),
            dcc.Dropdown(id="dropdown-mus", multi= True, options=[], maxHeight=300)
                ], style={"display": "none"}))
    ]),

#aqui entram os gráficos
    dbc.Row([
        dbc.Col(html.Div(id="graf"))
        ])
])
@callback(
    Output(component_id="titulo", component_property="children"),
    Output(component_id="titulo-info", component_property="children"),
    Output(component_id="label-par", component_property="children"),
    Output(component_id="label-art", component_property="children"),
    Output(component_id="label-mus", component_property="children"),
    Output(component_id="dropdown-par", component_property="options"),
    Output(component_id="dropdown-par", component_property="placeholder"),
    Output(component_id="dropdown-par", component_property="labels"),
    Output(component_id="dropdown-art", component_property="placeholder"),
    Output(component_id="dropdown-art", component_property="labels"),
    Output(component_id="dropdown-mus", component_property="placeholder"),
    Output(component_id="dropdown-mus", component_property="labels"),
    Input(component_id="radio-idioma", component_property="value"),
    )
def traduz_layout(idioma):
    t = TEXTOS[idioma]
    opcoes_par = [{"label": t["par"][k], "value": k} for k in PARAMETROS]
    return (t["titulo"], t["info"], t["sel_par"], t["sel_art"], t["sel_mus"],
            opcoes_par, t["placeholder_par"], t["drop_labels"],
            t["placeholder_art"], t["drop_labels"],
            t["placeholder_mus"], t["drop_labels"])

@callback(
    Output(component_id="artistas-ext", component_property="style"),
    Output(component_id="dropdown-ext", component_property="style"),
    Input(component_id="dropdown-par", component_property="value"),
    )
def mostra_drop(input_par):
    mostra = {"display": "block"}
    esconde = {"display": "none"}
#artistas: so depois de escolher o parametro / musicas: so na teia
    return (mostra if input_par else esconde,
            mostra if input_par == 'teia' else esconde)

@callback(
    Output(component_id="dropdown-mus", component_property="options"),
    Input(component_id="dropdown-art", component_property="value"),
    )
def drop_mus(input_art):
    options = []
    if input_art==None or input_art==[]:
        return []
    else:
        for i in input_art:
            art_lab = next(k for k, v in arts_dict.items() if v == i)
            musicas = list(
                dict.fromkeys(
                    df_nota_fun[df_nota_fun["corpus_id"] == i]["composition_name"].tolist()
                    ))
            for musica in musicas:
                options.append({
                    "label": f"{musica} - {art_lab}",
                    "value": musica})
    return options
    

def gera_tabela(input_par, input_art, t):
    nomes = {v: k for k, v in arts_dict.items()}
#sem artista selecionado, mostra todos
    selecionados = input_art or list(nomes)
    formato = {"function": "d3.format('.4f')(params.value)"}

    if input_par == "entropia":
        tabela = df_metrics[df_metrics["corpus_id"].isin(selecionados)].copy()
        tabela["corpus_id"] = tabela["corpus_id"].map(nomes)
        colunas = [{"field": "corpus_id", "headerName": t["h_artista"], "pinned": "left", "minWidth": 170}]
        for par, (prefixo, _) in METRICAS_PAR.items():
            colunas.append({"headerName": t["par"][par], "children": [
                {"field": f"{prefixo}_entropy", "headerName": t["h_entropia"], "valueFormatter": formato},
                {"field": f"{prefixo}_complexity", "headerName": t["h_complexidade"], "valueFormatter": formato}]})

    if input_par == "jsd":
#1 artista: todos os pares dele; 2 ou mais: apenas os pares entre os selecionados
        minimo = min(len(selecionados), 2)
        tabela = df_jsd.reset_index()
        pares = tabela["pair"].str.split(" - ")
        tabela["pair"] = [" - ".join(nomes[a] for a in par) for par in pares]
        tabela = tabela[[sum(a in selecionados for a in par) >= minimo for par in pares]]
        colunas = [{"field": "pair", "headerName": t["h_par"], "pinned": "left", "minWidth": 290}]
        for par, (_, coluna) in METRICAS_PAR.items():
            colunas.append({"field": coluna, "headerName": t["par"][par], "valueFormatter": formato})

    return dag.AgGrid(
        rowData=tabela.to_dict("records"),
        columnDefs=colunas,
        defaultColDef={"sortable": True, "minWidth": 150,
                       "wrapHeaderText": True, "autoHeaderHeight": True},
        columnSize="responsiveSizeToFit",
        style={"height": "680px"},
        className="ag-theme-alpine mb-4")

@callback(
    Output(component_id="graf", component_property="children"),
    Input(component_id="dropdown-par", component_property="value"),
    Input(component_id="dropdown-art", component_property="value"),
    Input(component_id="dropdown-mus", component_property="value"),
    Input(component_id="radio-idioma", component_property="value")
)
def gera_graficos(input_par, input_art, input_mus, idioma):
#textos do idioma selecionado
    t = TEXTOS[idioma]
#deixa zerado antes de qualquer input
    if input_par is None:
        return []

#as tabelas aparecem mesmo sem artista selecionado
    if input_par in ("entropia", "jsd"):
        return gera_tabela(input_par, input_art, t)

    if input_art is None or input_art == []:
        return []

    if input_par == "c_letras":
#cria lista vazia para graficos
        grafs = []
#itera para cada grafico
        for i in input_art:
#junta todas as palavras usadas pelo artista
            art_lab = next(k for k, v in arts_dict.items() if v == i)
            c = "".join(
                df_contorno[df_contorno["corpus_id"] == i]["c_word"].tolist()
                )
#conta o numero de apariçoes de cada letra e gera um dicionario
            di = {k: Counter(c)[k]
            for k in ['u', 'p', 'P', 'a', 'A', 's', 'S']
            }
#calcula porcentagem de uso
            total = sum(di.values())
            if total == 0:
                continue
            porcentagem = [
        (v / total) *100
        for v in di.values()
        ]
#gera os graficos
            fig = px.bar(
                x=list(di.keys()),
                y=list(porcentagem),
                labels={
                    "x": t["eixo_x"]["c_letras"],
                    "y": t["eixo_y"]
                },
                title=art_lab
            )
#centraliza o titulo
            fig.update_layout(title_x=0.5)
#da nome pra cada letra
            labels = t["c_desc"]
    #gera uma lista com os novos nomes e com os valores de aparição
            customdata = [
        [
            labels[k],
            v
        ]
        for k, v in di.items()
    ]
    #define o hover
            fig.update_traces(
                customdata=customdata,
        hovertemplate=
        f"{t['h_artista']}: {art_lab}<br>" +
        f"{t['eixo_x']['c_letras']}: " + "%{x}<br>" +
        f"{t['h_desc_c']}: " + "%{customdata[0]}<br>" +
        f"{t['h_pct']}: " + "%{y:.2f}%<br>" +
        f"{t['h_contagem']}: " + "%{customdata[1]}<br>" +
        "<extra></extra>"
    )
    #adiciona cada grafico em uma coluna 
            grafs.append(
                dbc.Col(
                    dcc.Graph(figure=fig),
                    width=4
                )
            )
    # caso a row encha ele automaticamente cria uma nova
        return dbc.Row(grafs)

    if input_par == "bi_c":
            #cria lista vazia para graficos
            grafs = []
            #itera para cada grafico
            for i in input_art:
                #junta todas as palavras usadas pelo artista
                art_lab = next(k for k, v in arts_dict.items() if v == i)
                palavras = df_contorno[df_contorno["corpus_id"] == i]["c_word"].dropna().astype(str)
                di = Counter(value[j:j+2]
                                 for value in palavras
                                 for j in range(len(value) - 1))
                di_20 = dict(di.most_common(20))
                #calcula porcentagem de uso
                total = sum(di.values())
                if total == 0:
                    continue
                porcentagem = [
            (v / total) *100
            for v in di_20.values()
            ]
                #gera os graficos
                fig = px.bar(
                    x=list(di_20.keys()),
                    y=list(porcentagem),
                    labels={
                        "x": t["eixo_x"]["bi_c"],
                        "y": t["eixo_y"]
                    },
                    title=art_lab
                )
                #centraliza o titulo
                fig.update_layout(title_x=0.5)
                #da nome pra cada letra
                labels = t["c_desc"]
                new_label = {key1 + key2: f"{value1} {t['seguido']} {value2.lower()}"
                                                  for key1, value1 in labels.items()
                                                  for key2, value2 in labels.items()}
                #gera uma lista com os novos nomes e com os valores de aparição
                customdata = [
            [
                new_label[k],
                v
            ]
            for k, v in di_20.items()
        ]
                #define o hover
                fig.update_traces(
                    customdata=customdata,
            hovertemplate=
            f"{t['h_artista']}: {art_lab}<br>" +
            f"{t['eixo_x']['bi_c']}: " + "%{x}<br>" +
            f"{t['h_desc_bi_c']}: " + "%{customdata[0]}<br>" +
            f"{t['h_pct']}: " + "%{y:.2f}%<br>" +
            f"{t['h_contagem']}: " + "%{customdata[1]}<br>" +
            "<extra></extra>"
        )
                #adiciona cada grafico em uma coluna 
                grafs.append(
                    dbc.Col(
                        dcc.Graph(figure=fig),
                        width=12
                    )
                )
            # caso a row encha ele automaticamente cria uma nova
            return dbc.Row(grafs)
    
    if input_par == "bi_r":
                #cria lista vazia para graficos
                grafs = []
                #itera para cada grafico
                for i in input_art:
                    #junta todas as palavras usadas pelo artista
                    art_lab = next(k for k, v in arts_dict.items() if v == i)
                    palavras = df_contorno[df_contorno["corpus_id"] == i]["r_word"].dropna().astype(str)
                    di = Counter(value[j:j+2]
                                     for value in palavras
                                     for j in range(len(value) - 1))
                    di_20 = dict(di.most_common(20))
                    #calcula porcentagem de uso
                    total = sum(di.values())
                    if total == 0:
                        continue
                    porcentagem = [
                (v / total) *100
                for v in di_20.values()
                ]
                    #gera os graficos
                    fig = px.bar(
                        x=list(di_20.keys()),
                        y=list(porcentagem),
                        labels={
                            "x": t["eixo_x"]["bi_r"],
                            "y": t["eixo_y"]
                        },
                        title=art_lab
                    )
                    #centraliza o titulo
                    fig.update_layout(title_x=0.5)
                    #da nome pra cada letra
                    labels = {
                            'a': '□□□□ □□□□ □□□□',
                            'b': '■□□□ □□□□ □□□□',
                            'c': '□□□■ □□□□ □□□□',
                            'd': '□□□□ ■□□□ □□□□',
                            'e': '□□□□ □□■□ □□□□',
                            'f': '□□□□ □□□□ ■□□□',
                            'g': '□□□□ □□□□ □■□□',
                            'h': '■□□■ □□□□ □□□□',
                            'i': '■□□□ ■□□□ □□□□',
                            'j': '■□□□ □□■□ □□□□',
                            'k': '■□□□ □□□□ ■□□□',
                            'l': '■□□□ □□□□ □■□□',
                            'm': '□□□■ □□■□ □□□□',
                            'n': '□□□■ □□□□ □■□□',
                            'o': '□□□□ ■□□□ ■□□□',
                            'p': '□□□□ □□■□ □■□□',
                            'q': '■□□■ □□■□ □□□□',
                            'r': '■□□■ □□□□ □■□□',
                            's': '■□□□ ■□□□ ■□□□',
                            't': '■□□□ □□■□ □■□□',
                            'u': '□□□■ □□■□ □■□□',
                            'v': '■□□■ □□■□ □■□□',
                            'w': '■□□□ □□■□ ■□■□',
                            'x': '■□□■ □□■□ ■□■□',
                            'y': '□□■□ ■□■□ ■□■□',
                            'z': '■□■□ ■□■□ ■□■□'
                        }
                    
                    new_label = {key1 + key2: f"{value1} {value2}"
                                                      for key1, value1 in labels.items()
                                                      for key2, value2 in labels.items()}
                    #gera uma lista com os novos nomes e com os valores de aparição
                    customdata = [
                [
                    new_label[k],
                    v
                ]
                for k, v in di_20.items()
            ]
                    #define o hover
                    fig.update_traces(
                        customdata=customdata,
                hovertemplate=
                f"{t['h_artista']}: {art_lab}<br>" +
                f"{t['eixo_x']['bi_r']}: " + "%{x}<br>" +
                f"{t['h_ataques']}: " + "%{customdata[0]}<br>" +
                f"{t['h_pct']}: " + "%{y:.2f}%<br>" +
                f"{t['h_contagem']}: " + "%{customdata[1]}<br>" +
                "<extra></extra>"
            )
                    #adiciona cada grafico em uma coluna 
                    grafs.append(
                        dbc.Col(
                            dcc.Graph(figure=fig),
                            width=12
                        )
                    )
                # caso a row encha ele automaticamente cria uma nova
                return dbc.Row(grafs)

    if input_par == "r_letras":
#cria lista vazia para graficos
        grafs = []
#itera para cada grafico
        for i in input_art:
#junta todas as palavras usadas pelo artista
            art_lab = next(k for k, v in arts_dict.items() if v == i)
            c = "".join(
                df_contorno[df_contorno["corpus_id"] == i]["r_word"].tolist()
                )
#conta o numero de apariçoes de cada letra e gera um dicionario
            di = {k: Counter(c)[k]
            for k in ['a', 'b', 'c', 'd', 'e', 'f', 'g','h', 'i', 'j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z']
            }
#calcula porcentagem de uso
            total = sum(di.values())
            if total == 0:
                continue
            porcentagem = [
        (v / total) *100
        for v in di.values()
        ]
#gera os graficos
            fig = px.bar(
                x=list(di.keys()),
                y=list(porcentagem),
                labels={
                    "x": t["eixo_x"]["r_letras"],
                    "y": t["eixo_y"]
                },
                title=art_lab
            )
#centraliza o titulo
            fig.update_layout(title_x=0.5)
#da nome pra cada letra
            labels = {
        'a': '□□□□ □□□□ □□□□',
        'b': '■□□□ □□□□ □□□□',
        'c': '□□□■ □□□□ □□□□',
        'd': '□□□□ ■□□□ □□□□',
        'e': '□□□□ □□■□ □□□□',
        'f': '□□□□ □□□□ ■□□□',
        'g': '□□□□ □□□□ □■□□',
        'h': '■□□■ □□□□ □□□□',
        'i': '■□□□ ■□□□ □□□□',
        'j': '■□□□ □□■□ □□□□',
        'k': '■□□□ □□□□ ■□□□',
        'l': '■□□□ □□□□ □■□□',
        'm': '□□□■ □□■□ □□□□',
        'n': '□□□■ □□□□ □■□□',
        'o': '□□□□ ■□□□ ■□□□',
        'p': '□□□□ □□■□ □■□□',
        'q': '■□□■ □□■□ □□□□',
        'r': '■□□■ □□□□ □■□□',
        's': '■□□□ ■□□□ ■□□□',
        't': '■□□□ □□■□ □■□□',
        'u': '□□□■ □□■□ □■□□',
        'v': '■□□■ □□■□ □■□□',
        'w': '■□□□ □□■□ ■□■□',
        'x': '■□□■ □□■□ ■□■□',
        'y': '□□■□ ■□■□ ■□■□',
        'z': '■□■□ ■□■□ ■□■□'
    }
    #gera uma lista com os novos nomes e com os valores de aparição
            customdata = [
        [
            labels[k],
            v
        ]
        for k, v in di.items()
    ]
    #define o hover
            fig.update_traces(
                customdata=customdata,
        hovertemplate=
        f"{t['h_artista']}: {art_lab}<br>" +
        f"{t['eixo_x']['r_letras']}: " + "%{x}<br>" +
        f"{t['h_ataques']}: " + "%{customdata[0]}<br>" +
        f"{t['h_pct']}: " + "%{y:.2f}%<br>" +
        f"{t['h_contagem']}: " + "%{customdata[1]}<br>" +
        "<extra></extra>"
    )
    #adiciona cada grafico em uma coluna 
            grafs.append(
                dbc.Col(
                    dcc.Graph(figure=fig),
                    width=12

                )
            )
    # caso a row encha ele automaticamente cria uma nova
        return dbc.Row(grafs)
    
    if input_par == "acordes":
#cria lista vazia para graficos
        grafs = []
#itera para cada grafico
        for i in input_art:
            art_lab = next(k for k, v in arts_dict.items() if v == i)
#puxa uma lista com todos os acordes usados
            c = df_harmonia[df_harmonia["corpus_id"] == i]["chord_symbol"].tolist()
#conta os mais usados e gera porcentagem
            di = Counter(c)
            di_20 = dict(di.most_common(20))
            total = sum(di.values())
            if total == 0:
                continue
            porcentagem = [
            (v / total) *100
            for v in di_20.values()
            ]
#gera os graficos
            fig = px.bar(
                x=list(di_20.keys()),
                y=list(porcentagem),
                labels={
                    "x": t["eixo_x"]["acordes"],
                    "y": t["eixo_y"]
                },
                title=art_lab
            )
            fig.update_layout(title_x=0.5)
            customdata= [
        [
            v
        ]
        for v in di_20.values()
    ]
    #define o hover
            fig.update_traces(customdata=customdata,
        hovertemplate=
        f"{t['h_artista']}: {art_lab}<br>" +
        f"{t['eixo_x']['acordes']}: " + "%{x}<br>" +
        f"{t['h_pct']}: " + "%{y:.2f}%<br>" +
        f"{t['h_contagem']}: " + "%{customdata[0]}<br>" +
        "<extra></extra>"
    )
    #adiciona cada grafico em uma coluna 
            grafs.append(
                dbc.Col(
                    dcc.Graph(figure=fig),
                    width=12

                )
            )
    # caso a row encha ele automaticamente cria uma nova
        return dbc.Row(grafs)
    
    if input_par == "cat_func":
#cria lista vazia para graficos
        grafs = []
#itera para cada grafico
        for i in input_art:
            art_lab = next(k for k, v in arts_dict.items() if v == i)
    #puxa uma lista com todos os acordes usados
            c = df_harmonia[df_harmonia["corpus_id"] == i]["functional_category"].tolist()
    #conta os mais usados e gera porcentagem
            di = Counter(c)
            di_20 = dict(di.most_common(20))
            total = sum(di.values())
            if total == 0:
                continue
            porcentagem = [
            (v / total) *100
            for v in di_20.values()
            ]
    #gera os graficos
            fig = px.bar(
                x=list(di_20.keys()),
                y=list(porcentagem),
                labels={
                    "x": t["eixo_x"]["cat_func"],
                    "y": t["eixo_y"]
                },
                title=art_lab
            )
            fig.update_layout(title_x=0.5)
            customdata= [
        [
            v
        ]
        for v in di_20.values()
    ]
    #define o hover
            fig.update_traces(customdata=customdata,
        hovertemplate=
        f"{t['h_artista']}: {art_lab}<br>" +
        f"{t['eixo_x']['cat_func']}: " + "%{x}<br>" +
        f"{t['h_pct']}: " + "%{y:.2f}%<br>" +
        f"{t['h_contagem']}: " + "%{customdata[0]}<br>" +
        "<extra></extra>"
    )
    #adiciona cada grafico em uma coluna 
            grafs.append(
                dbc.Col(
                    dcc.Graph(figure=fig),
                    width=12

                )
            )
    # caso a row encha ele automaticamente cria uma nova
        return dbc.Row(grafs)
    
    if input_par == "classes_func":
    #cria lista vazia para graficos
            grafs = []
    #itera para cada grafico
            for i in input_art:
                art_lab = next(k for k, v in arts_dict.items() if v == i)
        #puxa uma lista com todos os acordes usados
                c = df_harmonia[df_harmonia["corpus_id"] == i]["functional_category"].tolist()
        #conta os mais usados e gera porcentagem
                di = Counter(c)
                result = {}

                for key, value in di.items():
                    new_key = func_cat_to_func_class[key]
                    result[new_key] = result.get(new_key, 0) + value

                order = ['DIA','PRE','EC1','DT','NPS','aPRE','EC2','ind']
                result = {key: result.get(key, 0) for key in order}

                total = sum(result.values())
                if total == 0:
                    continue
                porcentagem = [
                (v / total) *100
                for v in result.values()
                ]
        #gera os graficos
                fig = px.bar(
                    x=list(result.keys()),
                    y=list(porcentagem),
                    labels={
                        "x": t["eixo_x"]["classes_func"],
                        "y": t["eixo_y"]
                    },
                    title=art_lab
                )
                fig.update_layout(title_x=0.5)
                labels = t["classes"]
                customdata= [
            [
                labels[k],
                v
            ]
            for k,v in result.items()
        ]
        #define o hover
                fig.update_traces(customdata=customdata,
            hovertemplate=
            f"{t['h_artista']}: {art_lab}<br>" +
            f"{t['eixo_x']['classes_func']}: " + "%{x}<br>" +
            f"{t['h_desc_classe']}: " + "%{customdata[0]}<br>" +
            f"{t['h_pct']}: " + "%{y:.2f}%<br>" +
            f"{t['h_contagem']}: " + "%{customdata[1]}<br>" +
            "<extra></extra>"
        )
        #adiciona cada grafico em uma coluna 
                grafs.append(
                    dbc.Col(
                        dcc.Graph(figure=fig),
                        width=12
                    )
                )
        # caso a row encha ele automaticamente cria uma nova
            return dbc.Row(grafs)
    
    if input_par == "nota_func" :
        grafs = []
        for i in input_art:
            art_lab = next(k for k, v in arts_dict.items() if v == i)
            keys = ['x', '1', '3', '5', '6', '7', '9', '11',
        '13', '14', 'b9/#9', '#11', 'b13']
            counts = Counter(df_nota_fun.loc[df_nota_fun["corpus_id"] == i, "note_function"])
            di = {k: counts[k] for k in keys}
            #calcula porcentagem de uso
            total = sum(di.values())
            if total == 0:
                continue
            porcentagem = [
        (v / total) *100
        for v in di.values()
        ]
            #gera os graficos
            fig = px.bar(
                x=list(di.keys()),
                y=list(porcentagem),
                labels={
                    "x": t["eixo_x"]["nota_func"],
                    "y": t["eixo_y"]
                },
                title=art_lab
            )
            #centraliza o titulo
            fig.update_layout(title_x=0.5)
            #da nome pra cada função
            fun_dic = t["notas_fun"]
            #gera uma lista com os novos nomes e com os valores de aparição
            customdata = [
        [
            fun_dic[k],
            v
        ]
        for k, v in di.items()
    ]
            #define o hover
            fig.update_traces(
                customdata=customdata,
        hovertemplate=
        f"{t['h_artista']}: {art_lab}<br>" +
        f"{t['h_nota_fun']}: " + "%{customdata[0]}<br>" +
        f"{t['h_pct']}: " + "%{y:.2f}%<br>" +
        f"{t['h_contagem']}: " + "%{customdata[1]}<br>"
        "<extra></extra>"
    )
            #adiciona cada grafico em uma coluna 
            grafs.append(
                dbc.Col(
                    dcc.Graph(figure=fig),
                    width=6
                )
            )
        # caso a row encha ele automaticamente cria uma nova
        return dbc.Row(grafs)
    
    if input_par == "perfil":
#cria lista vazia para graficos
        grafs = []
#itera para cada grafico
        for i in input_art:
#junta todas as palavras usadas pelo artista
            art_lab = next(k for k, v in arts_dict.items() if v == i)
            c = "".join(
                df_contorno[df_contorno["corpus_id"] == i]["r_word"].tolist()
                )
#conta o numero de apariçoes de cada letra e gera um dicionario
            di = {k: Counter(c)[k]
            for k in ['a', 'b', 'c', 'd', 'e', 'f', 'g','h', 'i', 'j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z']
            }
            vetorização = {'a': (0,0,0,0,0,0,0,0,0,0,0,0),
                           'b': (1,0,0,0,0,0,0,0,0,0,0,0),
                           'c': (0,0,0,1,0,0,0,0,0,0,0,0),
                           'd': (0,0,0,0,1,0,0,0,0,0,0,0),
                           'e': (0,0,0,0,0,0,1,0,0,0,0,0),
                           'f': (0,0,0,0,0,0,0,0,1,0,0,0),
                           'g': (0,0,0,0,0,0,0,0,0,1,0,0),
                           'h': (1,0,0,1,0,0,0,0,0,0,0,0),
                           'i': (1,0,0,0,1,0,0,0,0,0,0,0),
                           'j': (1,0,0,0,0,0,1,0,0,0,0,0),
                           'k': (1,0,0,0,0,0,0,0,1,0,0,0),
                           'l': (1,0,0,0,0,0,0,0,0,1,0,0),
                           'm': (0,0,0,1,0,0,1,0,0,0,0,0),
                           'n': (0,0,0,1,0,0,0,0,0,1,0,0),
                           'o': (0,0,0,0,1,0,0,0,1,0,0,0),
                           'p': (0,0,0,0,0,0,1,0,0,1,0,0),
                           'q': (1,0,0,1,0,0,1,0,0,0,0,0),
                           'r': (1,0,0,1,0,0,0,0,0,1,0,0),
                           's': (1,0,0,0,1,0,0,0,1,0,0,0),
                           't': (1,0,0,0,0,0,1,0,0,1,0,0),
                           'u': (0,0,0,1,0,0,1,0,0,1,0,0),
                           'v': (1,0,0,1,0,0,1,0,0,1,0,0),
                           'w': (1,0,0,0,0,0,1,0,1,0,1,0),
                           'x': (1,0,0,1,0,0,1,0,1,0,1,0),
                           'y': (0,0,1,0,1,0,1,0,1,0,1,0),
                           'z': (1,0,1,0,1,0,1,0,1,0,1,0)}
            dict_mult = {
        k: tuple(di[k] * x for x in v)
        for k, v in vetorização.items()
        }
            vetor_soma = tuple(map(sum, zip(*dict_mult.values())))
            vetor_figuras = ('■□□□ □□□□ □□□□','□■□□ □□□□ □□□□','□□■□ □□□□ □□□□',
        '□□□■ □□□□ □□□□','□□□□ ■□□□ □□□□','□□□□ □■□□ □□□□','□□□□ □□■□ □□□□',
        '□□□□ □□□■ □□□□','□□□□ □□□□ ■□□□','□□□□ □□□□ □■□□','□□□□ □□□□ □□■□',
        '□□□□ □□□□ □□□■')
            vetor_posição = ('1°','2°', '3°', '4°',
                        '5°', '6°', '7°', '8°', '9°', '10°',
                        '11°', '12°')
            
            dict_posição_figuras = dict(zip(vetor_posição, vetor_figuras))
            dict_posição_soma = dict(zip(vetor_posição, vetor_soma))
#calcula porcentagem de uso
            total = sum(vetor_soma)
            if total == 0:
                continue
            porcentagem = [
        v / total *100
        for v in vetor_soma
        ]

#gera os graficos
            fig = px.bar(
                x=list(dict_posição_soma.keys()),
                y=list(porcentagem),
                labels={
                    "x": t["eixo_x"]["perfil"],
                    "y": t["eixo_y"]
                },
                title=art_lab
            )

            fig.update_layout(title_x=0.5)
    #gera uma lista com os novos nomes e com os valores de aparição
            customdata = [
        [
            dict_posição_figuras[k],
            v
        ]
        for k, v in dict_posição_soma.items()
    ]      
    #define o hover
            fig.update_traces(
                customdata=customdata,
        hovertemplate=
        f"{t['h_artista']}: {art_lab}<br>" +
        f"{t['eixo_x']['perfil']}: " + "%{x} %{customdata[0]} <br>" +
        f"{t['h_pct']}: " + "%{y:.2f}%<br>" +
        f"{t['h_contagem']}: " + "%{customdata[1]}<br>" +
        "<extra></extra>"
    )
    #adiciona cada grafico em uma coluna 
            grafs.append(
                dbc.Col(
                    dcc.Graph(figure=fig),
                    width=12

                )
            )
    # caso a row encha ele automaticamente cria uma nova
        return dbc.Row(grafs) 
    
    if input_par == "teia":
        grafs=[]
        if input_mus==None or input_mus==[]:
            return []
        else:
            for i in input_mus:
                art1= df_nota_fun[df_nota_fun["composition_name"] == i]["corpus_id"].tolist() 
                art2= art1[0]
                art_lab = next(k for k, v in arts_dict.items() if v == art2)                                                     
                m = df_nota_fun[df_nota_fun["composition_name"] == i]["mode"].tolist()
                modo = m[0]
                notas = df_nota_fun[df_nota_fun["composition_name"] == i]["scale_degree"].tolist()
                funções = df_nota_fun[df_nota_fun["composition_name"] == i]["note_function"].tolist()
                funções_dic = {nf: t["teia_grupos"][grupo]
                               for nf, grupo in NF_PARA_GRUPO.items()}
                funções_hover = [funções_dic[x] for x in funções]
                raio = {'x': 1,
                            '1': 2, '3': 2, '5': 2,
                            '6': 3, '7': 3,
                            '9': 4, '11': 4, '13': 4, '14': 4,
                            'b9/#9': 5, '#11': 5, 'b13': 5}
                raio_função = [raio[x] for x in funções]
                if modo == "minor":
                    ângulo = {'1': 90,
                                '#1/b2': 60,
                                '2': 30,
                                '3': 0,
                                '#3': 330,
                                '4': 300,
                                '#4/b5': 270,
                                '5': 240,
                                '6': 210,
                                '#6': 180,
                                'b7': 150,
                                '7': 120}
                    ângulo_nota = [ângulo[x] for x in notas]
                if modo == "major":
                    ângulo = {'1': 90,
                                '#1/b2': 60,
                                '2': 30,
                                '#2/b3': 0,
                                '3': 330,
                                '4': 300,
                                '#4/b5': 270,
                                '5': 240,
                                '#5/b6': 210,
                                '6': 180,
                                '#6/b7': 150,
                                '7': 120}
                    ângulo_nota = [ângulo[x] for x in notas]
                nf = list(zip(raio_função, ângulo_nota))
                if not nf:
                    continue
                nf_contagem = Counter(nf)
                ordenado = sorted(nf_contagem.items(),
                                key=lambda x: x[1],  # ordena pela contagem
                                reverse=True
                                )
                nf2_lista = [nf_contagem[x] for x in nf]
                nf_custom = list(zip(funções_hover , notas, nf2_lista))
                keys = [k for k, v in ordenado]
                porcentagem = [
                    100 * v / sum(nf_contagem.values())
                    for k, v in ordenado
                    ]
                porcentagem_dict = dict(zip(keys, porcentagem))
                porcentagem_array = [porcentagem_dict[x] for x in nf]

                def faixa(p):
                    if p < 2:
                        return "0% ~ 2%"
                    elif p < 4:
                        return "2% ~ 4%"
                    elif p < 6:
                        return "4% ~ 6%"
                    elif p < 8:
                        return "6% ~ 8%"
                    elif p < 10:
                        return "8% ~ 10%"
                    else:
                        return "> 10%"

               

                fig = px.scatter_polar(r=raio_função, theta=ângulo_nota, color=porcentagem_array,
                                    color_continuous_scale=[
                                            "#1200A8",
                                            "#6A00C8",
                                            "#B12A9B",
                                            "#D95F5F",
                                            "#F5A832",
                                            "#EAEA1A"])

                
                fig.update_layout(coloraxis_colorbar=dict(
                    title=t["colorbar"],
                    tickvals=[1, 3, 5, 7, 9, 11],
                    ticktext=[
                        "0%-2%",
                        "2%-4%",
                        "4%-6%",
                        "6%-8%",
                        "8%-10%",
                        ">10%"]),coloraxis=dict(cmin=0,cmax=12),title={"text": f"{i} - {art_lab}", "x": 0.435, "xanchor": "center"})
                        
                
                if modo == "major":
                    fig.update_layout(polar=dict(angularaxis=dict(
                        tickmode="array",
                        tickvals=[0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330],
                        ticktext=["", "2", "", "1", "7", "", "6", "", "5", "","4","3"]), radialaxis=dict(
                        range=[0, 5],
                        tickmode="array",
                        tickvals=[0, 1, 2, 3, 4, 5],
                        ticktext=["", "", "", "", "",""])))
                
                if modo == "minor":
                    fig.update_layout(polar=dict(angularaxis=dict(
                        tickmode="array",
                        tickvals=[0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330],
                        ticktext=["3", "2", "", "1", "", "7", "", "6", "5", "","4",""]), radialaxis=dict(
                        range=[0, 5],
                        tickmode="array",
                        tickvals=[0, 1, 2, 3, 4, 5],
                        ticktext=["", "", "", "", "", ""])))
                    
                fig.update_traces(customdata=nf_custom,
                                hovertemplate=
                                f"{t['h_artista']}: {art_lab}<br>" +
                                f"{t['h_musica']}: {i}<br>" +
                                f"{t['h_grau']}: " + "%{customdata[1]}<br>" +
                                f"{t['h_nota_funcao']}: " + "%{customdata[0]}<br>" +
                                f"{t['h_pct']}: " + "%{marker.color:.2f}%<br>" +
                                f"{t['h_contagem']}: " + "%{customdata[2]}<br>" +
                                "<extra></extra>"
                                )
                grafs.append(dbc.Col(dcc.Graph(figure=fig),width=6))
        return dbc.Row(grafs)

    
@callback(
    Output(component_id="info", component_property="children"),
    Input(component_id="dropdown-par", component_property="value"),
    Input(component_id="radio-idioma", component_property="value")
    )
def info(input_par, idioma):
    t = TEXTOS[idioma]
    if input_par == None:
        return None

    if input_par == "acordes":
        return dbc.Col(html.H6(
            [t["info_acordes_1"],
            html.Br(),
            t["info_acordes_2"]],
            className="text-center fs-1, mb-4"), width={"size": 12, "offset": 0, "order": 1})

    if input_par == "cat_func":
        return dbc.Col(html.H6(
            t["info_cat_func"],
                               className="text-center fs-1, mb-4"), width={"size": 12, "offset": 0, "order": 1})

    if input_par in ("bi_c", "bi_r"):
        return dbc.Col(html.H6(
            t["info_bi"],
                                className="text-center fs-1, mb-4"), width={"size": 12, "offset": 0, "order": 1})
    

######################
## RODA O DASHBOARD ##
######################
            
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8050)))

# if __name__ == "__main__":
#     app.run(debug=True)
