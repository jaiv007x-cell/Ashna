
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
from typing import List, Optional
import json, math, csv

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / 'frontend'
DATA_DIR = BASE_DIR / 'data'
DATA_DIR.mkdir(exist_ok=True)

app = FastAPI(title='Chandelier Studio API', version='2.0.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
app.mount('/assets', StaticFiles(directory=str(FRONTEND_DIR / 'assets')), name='assets')
app.mount('/exports', StaticFiles(directory=str(FRONTEND_DIR / 'exports')), name='exports')

class DesignRequest(BaseModel):
    style: str = 'Luxury modern'
    material: str = 'Brass'
    width_mm: float = 812
    height_mm: float = 1400
    body_count: int = 3
    complexity: float = 1.35
    notes: str = ''
    metal_rate: float = 850
    shade_rate: float = 480
    fabrication_multiplier: float = 1.85
    margin_multiplier: float = 1.35

@app.get('/api/health')
def health():
    return {'status': 'ok', 'app': 'Chandelier Studio API'}

@app.get('/')
def root():
    return FileResponse(str(FRONTEND_DIR / 'chandelier-studio-app.html'))

@app.get('/app')
def app_page():
    return FileResponse(str(FRONTEND_DIR / 'chandelier-studio-app.html'))

def idea_bank(style: str, material: str, notes: str):
    base = {
        'Luxury modern': [
            'Use concealed LED glow inside the center body to keep the fixture clean while giving the porcelain a soft internal light.',
            'Mix aged brass with slightly darker terminal finials so the fixture reads more sculptural at a distance.',
            'Increase the center pendant scale by 8-12 percent to create a subtle hierarchy.'
        ],
        'Classic crystal': [
            'Add stepped cups and crystal drops only below the primary focal points so the model stays elegant, not crowded.',
            'Use warm polished brass for ballroom or hospitality projects.',
            'Introduce a secondary lower ring if the room height allows a fuller silhouette.'
        ],
        'Brass lantern': [
            'Push the ribbed shade detail and keep the frame thin so the lantern effect stays refined.',
            'Try blackened brass for the frame and warmer aged brass for the finials.',
            'Use a wider spread for gallery-scale installations.'
        ],
        'Minimal sculptural': [
            'Reduce visible joints and exaggerate proportion rather than ornament.',
            'Use matte plaster or porcelain shades with low-sheen metalwork.',
            'Keep spacing wide and use precise repetition to make the composition architectural.'
        ]
    }
    ideas = base.get(style, base['Luxury modern'])[:]
    if material.lower() == 'crystal':
        ideas.append('Add a controlled crystal layer only around the center core so the costing and maintenance stay manageable.')
    if 'hotel' in notes.lower() or 'banquet' in notes.lower():
        ideas.append('Prepare two versions: a hero render model and a maintenance-friendly production BOM version for hospitality procurement.')
    ideas.append(f'Design summary: {notes[:180] or "No additional notes."}')
    return ideas

def costing(req: DesignRequest):
    scale_factor = max((req.width_mm * req.height_mm) / 1_000_000, 0.65)
    material_cost = ((req.metal_rate * 0.8) + (req.shade_rate * req.body_count)) * req.complexity * scale_factor
    labor_cost = material_cost * (req.fabrication_multiplier - 1 + 0.35)
    total_cost = (material_cost + labor_cost) * req.margin_multiplier
    return {
        'material_cost': round(material_cost, 2),
        'labor_cost': round(labor_cost, 2),
        'total_cost': round(total_cost, 2)
    }

@app.post('/api/ideas')
def generate_ideas(req: DesignRequest):
    return {'ideas': idea_bank(req.style, req.material, req.notes)}

@app.post('/api/cost')
def calculate_cost(req: DesignRequest):
    return costing(req)

@app.post('/api/analyze')
async def analyze_design(
    style: str = Form('Luxury modern'),
    material: str = Form('Brass'),
    width_mm: float = Form(812),
    height_mm: float = Form(1400),
    body_count: int = Form(3),
    complexity: float = Form(1.35),
    notes: str = Form(''),
    files: Optional[List[UploadFile]] = File(default=None)
):
    uploaded = []
    if files:
        for f in files:
            uploaded.append({'filename': f.filename, 'content_type': f.content_type})
    req = DesignRequest(
        style=style, material=material, width_mm=width_mm, height_mm=height_mm,
        body_count=body_count, complexity=complexity, notes=notes
    )
    result = {
        'summary': {
            'recommended_structure': 'Triple pendant composition' if body_count == 3 else f'{body_count}-body composition',
            'primary_material': material,
            'style_direction': style,
            'estimated_measurements': {
                'overall_width_mm': width_mm,
                'overall_height_mm': height_mm,
                'body_count': body_count
            }
        },
        'ideas': idea_bank(style, material, notes),
        'costing': costing(req),
        'uploads': uploaded
    }
    out = DATA_DIR / 'latest-analysis.json'
    out.write_text(json.dumps(result, indent=2), encoding='utf-8')
    return result

@app.post('/api/export/spec')
def export_spec(req: DesignRequest):
    payload = {
        'style': req.style,
        'material': req.material,
        'width_mm': req.width_mm,
        'height_mm': req.height_mm,
        'body_count': req.body_count,
        'complexity': req.complexity,
        'notes': req.notes,
        'costing': costing(req)
    }
    target = DATA_DIR / 'chandelier-spec.json'
    target.write_text(json.dumps(payload, indent=2), encoding='utf-8')
    return FileResponse(str(target), filename='chandelier-spec.json', media_type='application/json')

@app.post('/api/export/csv')
def export_csv(req: DesignRequest):
    vals = costing(req)
    target = DATA_DIR / 'chandelier-costing.csv'
    with target.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['item', 'value'])
        for k, v in vals.items():
            writer.writerow([k, v])
    return FileResponse(str(target), filename='chandelier-costing.csv', media_type='text/csv')
