from pathlib import Path
import numpy as np
import pandas as pd


# Bloco 1: Configurações iniciais
rng = np.random.default_rng(42)
n = 10_000
start_date = pd.Timestamp('2025-01-01')

# Bloco 2: Catálogo e listas de apoio
catalogo = {
    'Vestuário': {
        'Camiseta': 79.90,
        'Vestido Midi': 189.90,
        'Calça': 159.90,
        'Camisa': 129.90,
    },
    'Calçados': {
        'Bota': 279.90,
        'Tênis': 489.90,
        'Sandália': 159.90, 
        'Sapatilha': 89.90,
    },
    'Bolsas': {
        'Bolsa transversal': 159.90, 
        'Mochila': 389.90, 
        'Carteira': 79.90,
    },
    'Acessórios': {
        'Colar': 109.90,
        'Brinco': 59.90,
        'Cinto': 89.90,
        'Óculos': 199.90,
    },
    'Moda esportiva': {
        'Legging': 119.90,
        'Top': 59.90,
        'Conjunto fitness': 169.90,
    },
    'Moda íntima': {
        'Sutiã': 29.90,
        'Calcinha': 19.90,
        'Pijama': 59.90,
    },
}

canais = ['E-commerce', 'Marketplace', 'Loja física', 'Instagram', 'WhatsApp']

status = ['Concluído', 'Cancelado', 'Em processamento', 'Enviado', 'Devolvido']

# 27 capitais + grandes cidades do interior
cidades = [
    # Capitais
    'Rio Branco', 'Maceió', 'Macapá', 'Manaus', 'Salvador', 'Fortaleza', 'Brasília',
    'Vitória', 'Goiânia', 'São Luís', 'Cuiabá', 'Campo Grande', 'Belo Horizonte',
    'Belém', 'João Pessoa', 'Curitiba', 'Recife', 'Teresina', 'Rio de Janeiro',
    'Natal', 'Porto Alegre', 'Porto Velho', 'Boa Vista', 'Florianópolis',
    'São Paulo', 'Aracaju', 'Palmas',
    # Interior
    'Campinas', 'Santos', 'Ribeirão Preto', 'São José dos Campos', 'Sorocaba',
    'Guarulhos', 'Osasco', 'Niterói', 'Petrópolis', 'Campos dos Goytacazes',
    'Juiz de Fora', 'Uberlândia', 'Contagem', 'Montes Claros', 'Londrina',
    'Maringá', 'Joinville', 'Blumenau', 'Caxias do Sul', 'Pelotas',
    'Feira de Santana', 'Vitória da Conquista', 'Caruaru', 'Petrolina',
    'Juazeiro do Norte', 'Imperatriz', 'Santarém', 'Ananindeua',
    'Anápolis', 'Dourados', 'Araguaína',
]


# Bloco 3: Geração das datas e clientes
dates = start_date + pd.to_timedelta(rng.integers(0, 365, n), unit='D')

clientes = pd.DataFrame({
    'cliente_id': range(1, 801),
    'cidade': rng.choice(cidades, 800),
})

# Categoria, produto e preço amarrados ao catálogo (com sazonalidade em nov/dez)
categorias_lista = list(catalogo.keys())
categorias_sorteadas = []
produtos_sorteados = []
precos_sorteados = []

for month in dates.month:
    probs = [0.30, 0.20, 0.15, 0.15, 0.10, 0.10] if month < 11 else [0.35, 0.20, 0.20, 0.12, 0.08, 0.05]
    cat = rng.choice(categorias_lista, p=probs)
    prod = rng.choice(list(catalogo[cat].keys()))
    categorias_sorteadas.append(cat)
    produtos_sorteados.append(prod)
    precos_sorteados.append(catalogo[cat][prod])

pedidos = pd.DataFrame({
    'pedido_id': range(10001, 10001 + n),
    'data': dates.strftime('%Y-%m-%d'),
    'produto': produtos_sorteados,
    'categoria': categorias_sorteadas,
    'cliente_id': rng.integers(1, 801, n),
    'canal': rng.choice(canais, size=n),
    'quantidade': rng.choice([1, 2, 3, 4], size=n, p=[0.6, 0.25, 0.1, 0.05]),
    'preco_unitario': precos_sorteados,
    'status': rng.choice(status, size=n, p=[0.55, 0.08, 0.10, 0.15, 0.12]),
})

colunas = [
    'pedido_id', 'data', 'produto', 'categoria',
    'cliente_id', 'cidade', 'canal', 'quantidade',
    'preco_unitario', 'status'
]
df = pedidos.merge(clientes, on='cliente_id')[colunas]

# Bloco 4: Sujeiras intencionais (para praticar limpeza)
df.loc[0:19, 'preco_unitario'] = np.nan
df.loc[20:29, 'data'] = 'inválida'
df.loc[30:39, 'categoria'] = ' vestuário '
df = pd.concat([df, df.iloc[40:65]], ignore_index=True)

# Bloco 5: Embaralhar e salvar em CSV
pasta_data = Path(__file__).resolve().parent.parent / 'data'
pasta_data.mkdir(exist_ok=True)
saida = pasta_data / 'sales.csv'
df.sample(frac=1, random_state=42).to_csv(saida, index=False)
print(f'Dataset gerado com {len(df)} linhas em: {saida}')