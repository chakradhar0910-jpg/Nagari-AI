# 🤝 CONTRIBUTING.md – Nagara AI

## Team Workflow & Development Standards

Welcome to the Nagara AI team! This guide ensures clean, consistent collaboration across all 5 members.

---

## 🌿 Git Branching Strategy

```
main
├── develop          ← Integration branch
│   ├── feature/frontend-ui        (Member 1)
│   ├── feature/backend-api        (Member 2)
│   ├── feature/database-layer     (Member 3)
│   ├── feature/ai-intelligence    (Member 4)
│   └── feature/maps-analytics     (Member 5)
```

### Workflow
```bash
# 1. Always branch from develop
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name

# 2. Make changes, commit often
git add .
git commit -m "feat(tourism): add crowd prediction chart"

# 3. Push and open Pull Request to develop
git push origin feature/your-feature-name
```

---

## 📝 Commit Message Format

```
type(scope): short description

Types:
  feat     – New feature
  fix      – Bug fix
  docs     – Documentation
  style    – UI/CSS changes
  refactor – Code restructuring
  test     – Test additions
  chore    – Maintenance

Examples:
  feat(ai): add Gemini vision integration
  fix(database): resolve complaint insert NULL error
  style(tourism): update card hover animations
  docs(api): add endpoint documentation
```

---

## 🏗️ Code Standards

### Python Style
- Follow **PEP 8** formatting
- Max line length: **100 characters**
- Type hints where possible
- Docstrings on all public functions

```python
def calculate_health_score(area: str) -> dict:
    """
    Calculate comprehensive health score for a city area.
    
    Args:
        area: Name of the city area (e.g., "Madhapur")
    
    Returns:
        dict with total_score, grade, breakdown, and trend data
    """
    ...
```

### Streamlit Pages
- Always use `st.set_page_config()` at the top
- Include the CSS block for consistent dark theme
- Use `sys.path.insert()` for cross-module imports
- Keep page titles consistent with sidebar icons

### Error Handling
```python
# Always handle database and API errors gracefully
try:
    result = call_gemini(prompt)
except Exception as e:
    st.error(f"AI service temporarily unavailable. {str(e)}")
    result = _offline_fallback(prompt)
```

---

## 🧪 Testing

### Running Tests
```bash
cd tests
python -m pytest -v
```

### What to Test
- **Member 2**: All API endpoints (status codes, response schema)
- **Member 3**: Database CRUD operations, seed data integrity
- **Member 4**: AI fallback logic, health score calculations
- **Member 5**: Map generation (no crashes), analytics functions

---

## 📋 Pull Request Checklist

Before submitting a PR:
- [ ] Code follows PEP 8 and project standards
- [ ] No hardcoded API keys or secrets
- [ ] Offline fallback tested (without API key)
- [ ] No breaking changes to existing interfaces
- [ ] README/docs updated if new features added
- [ ] PR description explains what changed and why

---

## 🔐 Security Rules

1. **NEVER** commit API keys or passwords
2. Use `.env` file locally (it's in `.gitignore`)
3. Use `os.environ.get()` for all secrets
4. Validate all user inputs before database insert
5. Never expose raw database errors to users

---

## 📂 File Ownership

| File / Folder | Owner | Do Not Edit Without Permission |
|---------------|-------|-------------------------------|
| `app.py` | Member 1 | Shared – coordinate changes |
| `pages/*.py` | Member 1 | Primary owner |
| `backend/main.py` | Member 2 | Member 2 primary |
| `database/db_manager.py` | Member 3 | Member 3 primary |
| `ai/*.py` | Member 4 | Member 4 primary |
| `maps/*.py`, `analytics/*.py` | Member 5 | Member 5 primary |
| `requirements.txt` | All | Any member can add; discuss removals |

---

## 🚀 Release Checklist (Hackathon Day)

- [ ] All features merged to `develop`
- [ ] Final merge to `main`
- [ ] `.env.example` updated with any new variables
- [ ] `requirements.txt` complete and tested
- [ ] `README.md` reflects all features
- [ ] Demo video recorded
- [ ] Presentation slides prepared
- [ ] Live deployment URL ready

---

*Happy coding, Team Nagara AI! 🏙️*
