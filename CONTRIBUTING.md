# 👨‍💻 Contributing Guide

Obrigado por considerar contribuir com o DJ Playlist Automator! 🎉

## 🚀 Setup para Desenvolvimento

### 1. Fork e Clone

```bash
git fork https://github.com/yourusername/djdownloader
git clone https://github.com/SEU_USERNAME/djdownloader
cd djdownloader
```

### 2. Ambiente de Desenvolvimento

```bash
# Crie virtual environment
python3.10 -m venv venv
source venv/bin/activate

# Instale dependências de desenvolvimento
pip install -r requirements-dev.txt

# Instale em modo editável
pip install -e .
```

### 3. Configure Pre-commit Hooks (Opcional)

```bash
pip install pre-commit
pre-commit install
```

## 🧪 Rodando Testes

```bash
# Todos os testes
pytest

# Com coverage
pytest --cov=src --cov-report=html

# Teste específico
pytest tests/unit/test_camelot.py

# Modo verbose
pytest -v
```

## 🎨 Code Style

Este projeto segue padrões estritos de código:

### Formatação

```bash
# Black (auto-formatter)
black src/ tests/

# Isort (import sorting)
isort src/ tests/
```

### Linting

```bash
# Ruff (linter rápido)
ruff check src/

# Mypy (type checking)
mypy src/
```

### Padrões

- **Line length**: 100 caracteres
- **Docstrings**: Google style
- **Type hints**: Obrigatório em funções públicas
- **Naming**:
  - Classes: `PascalCase`
  - Funções: `snake_case`
  - Constantes: `UPPER_SNAKE_CASE`
  - Private: `_underscore_prefix`

## 📝 Convenções de Commit

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: adiciona suporte a AIFF
fix: corrige detecção de BPM em dubstep
docs: atualiza README com exemplos
refactor: reorganiza estrutura de downloaders
test: adiciona testes para Camelot conversion
chore: atualiza dependências
```

## 🏗️ Estrutura de Módulos

```python
# Cada módulo deve ter:
src/
└── my_module/
    ├── __init__.py       # Exports públicos
    ├── models.py         # Data classes (se aplicável)
    ├── main_logic.py     # Lógica principal
    └── utils.py          # Helpers (se necessário)

# Testes correspondentes:
tests/
└── unit/
    └── test_my_module.py
```

## 🧩 Como Contribuir

### 1. Escolha uma Issue

Procure por issues com labels:
- `good first issue`: Bom para iniciantes
- `help wanted`: Precisamos de ajuda
- `enhancement`: Nova feature
- `bug`: Correção de bug

### 2. Crie uma Branch

```bash
git checkout -b feat/minha-feature
# ou
git checkout -b fix/corrige-bug
```

### 3. Desenvolva

1. **Escreva código** seguindo os padrões
2. **Adicione testes** (cobertura mínima: 80%)
3. **Documente** (docstrings + README se necessário)
4. **Rode testes** localmente

### 4. Commit e Push

```bash
git add .
git commit -m "feat: adiciona suporte a AIFF"
git push origin feat/minha-feature
```

### 5. Abra Pull Request

- Título claro e descritivo
- Descrição com contexto e motivação
- Screenshots/GIFs se aplicável (UI changes)
- Mencione issue relacionada (`Closes #123`)

## 📚 Áreas para Contribuição

### Features Desejadas (v1.1)

1. **Cache de Análises**
   - SHA256 hash do arquivo como key
   - Armazenar em JSON local
   - Evitar reprocessamento

2. **Interface Web**
   - Flask backend
   - Celery para processamento assíncrono
   - Frontend com Tailwind CSS

3. **Export para DJ Software**
   - Traktor (.nml)
   - Rekordbox (.xml)
   - Serato (crates)

4. **Playlist Incremental**
   - Detectar tracks novas desde última sync
   - Baixar apenas o delta

### Melhorias Conhecidas

1. **Spotify Module**
   - Buscar gêneros reais dos artistas (atualmente placeholder)
   - Suporte a playlists privadas com User Authorization

2. **Audio Analysis**
   - Implementar cálculo real de energia
   - Adicionar detecção de tonalidade (major/minor) mais precisa

3. **Download System**
   - Adicionar mais fontes (SoundCloud, Bandcamp)
   - Implementar cache de queries de busca

4. **Metadata**
   - Suporte a mais formatos (ALAC, OGG)
   - Tags customizadas por software de DJ

## 🐛 Reportando Bugs

Ao reportar um bug, inclua:

1. **Versão**: `python -m src.cli --version`
2. **Sistema**: OS, Python version
3. **Descrição**: O que aconteceu vs o esperado
4. **Reprodução**: Passos para reproduzir
5. **Logs**: Output com `--verbose`
6. **Contexto**: URL da playlist (se aplicável)

## 💡 Propondo Features

Para propor uma feature:

1. **Verifique** se já não existe issue similar
2. **Descreva** o problema que resolve
3. **Proponha** solução técnica
4. **Considere** impacto em performance/compatibilidade

## 📖 Documentação

### Atualizando Docs

Se sua mudança afeta usuários, atualize:

- `README.md`: Features principais
- `QUICKSTART.md`: Se altera workflow básico
- Docstrings: Sempre atualize docstrings de funções modificadas

### Memory Bank

Para mudanças arquiteturais significativas, atualize:

- `systemPatterns.md`: Novos padrões de design
- `techContext.md`: Novas dependências
- `activeContext.md`: Decisões técnicas

## 🔍 Code Review

Ao revisar PRs, verifique:

- ✅ Testes passam
- ✅ Code style correto (black + ruff)
- ✅ Type hints presentes
- ✅ Docstrings claros
- ✅ Sem código comentado
- ✅ Sem print() para debug (use logger)
- ✅ Tratamento de erros apropriado

## 🙏 Reconhecimento

Contribuidores serão reconhecidos em:

1. `README.md` (seção de agradecimentos)
2. Release notes
3. GitHub contributors page

## 📞 Dúvidas?

- **Issues**: Para perguntas técnicas
- **Discussions**: Para ideias e discussões gerais
- **Email**: Para questões privadas

---

**Obrigado por contribuir! 🎧🎉**
