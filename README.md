# Siber Güvenlik ve Yapay Zeka Topluluğu — Stand Haftası AI Filtre Uygulaması

Bkz. [PRODUCT.md](PRODUCT.md) (ürün kararları) ve [PLAN.md](PLAN.md) (uygulama planı).

## Kurulum

```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\download_models.py
```

## Çalıştırma

```bash
.venv\Scripts\streamlit run app\main.py
```

## Çerçeveleri yeniden üretmek için

```bash
.venv\Scripts\python scripts\generate_frames.py
```

## Logoyu yeniden işlemek için (kalite yükseltme)

```bash
.venv\Scripts\python scripts\prepare_assets.py <kaynak_görsel_yolu>
```
