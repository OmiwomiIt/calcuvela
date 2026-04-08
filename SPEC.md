# Calculadora Velas Artesanales - SPEC.md

## 1. Project Overview

- **Project Name**: Calculadora Velas Artesanales
- **Type**: Web Application (SPA)
- **Core Functionality**: Complete cost management system for artisan candle making business with recipe management, material costing, and intelligent pricing calculator
- **Target Users**: Artisan candle makers and small business owners

## 2. UI/UX Specification

### Layout Structure

- **Navigation**: Left sidebar (280px) with collapsible menu
- **Main Content**: Right area with header bar and content panels
- **Responsive Breakpoints**:
  - Mobile: < 768px (sidebar becomes hamburger menu)
  - Tablet: 768px - 1024px
  - Desktop: > 1024px

### Visual Design

**Color Palette**:
- Primary: `#1E3A5F` (Deep Navy Blue)
- Secondary: `#F4E4D4` (Warm Cream)
- Accent: `#D4A574` (Copper/Bronze)
- Success: `#2E7D4A` (Forest Green)
- Warning: `#D4A018` (Amber)
- Error: `#C75450` (Terracotta Red)
- Background: `#FAF8F5` (Off-white)
- Surface: `#FFFFFF` (White)
- Text Primary: `#1A1A1A` (Near Black)
- Text Secondary: `#6B6B6B` (Gray)

**Typography**:
- Font Family: `DM Sans` (Google Fonts)
- Headings: 700 weight
  - H1: 32px
  - H2: 24px
  - H3: 20px
  - H4: 16px
- Body: 400 weight, 14px
- Small: 12px

**Spacing System**:
- Base unit: 4px
- Common spacing: 8px, 12px, 16px, 24px, 32px

**Visual Effects**:
- Card shadows: `0 2px 8px rgba(30, 58, 95, 0.08)`
- Hover transitions: 200ms ease
- Border radius: 8px (cards), 6px (buttons), 4px (inputs)

### Components

**Navigation Items**:
- Dashboard (icon: chart)
- Insumos (icon: box)
- Recetas (icon: book)
- Calculadora (icon: calculator)
- Settings (icon: gear)

**UI Components**:
- Data tables with sorting, filtering, pagination
- Modal dialogs for forms
- Toast notifications for actions
- File upload for CSV import
- Currency input with MXN/USD toggle
- Percentage sliders with visual feedback

## 3. Functionality Specification

### 3.1 Gestión de Insumos

**Data Fields**:
- ID (auto-generated UUID)
- Nombre (string, required)
- Categoría (enum: cera, fragancia, mecha, recipiente, empaque, otros)
- Unidad (enum: kg, gramo, unidad, ml, paquete)
- Precio Unitario MXN (decimal)
- Precio Unitario USD (calculated)
- Proveedor (string, optional)
- Notas (text, optional)
- Fecha de creación (auto)
- Fecha de modificación (auto)

**Operations**:
- Create: Form modal with validation
- Read: Paginated table (20 items/page)
- Update: Same form as create, pre-filled
- Delete: Confirmation modal
- Import CSV: Upload file, preview, confirm
- Export CSV: Download all records

**Currency Conversion**:
- Store MXN price
- Auto-calculate USD using exchange rate (configurable)
- Default rate: 20 MXN = 1 USD (17.5)

### 3.2 Definición de Recetas

**Data Fields**:
- ID (auto-generated UUID)
- Nombre (string, required)
- Descripción (text)
- Tipo (enum: contenedor, molde, votiva)
- Peso Total Cera (grams)
- Porcentaje Fragancia (%)
- Tipo de Mecha (string)
- Recipiente (reference to Insumos)
- Color (string - hex)
- Notas de Proceso (text)
- Insumos Usados (array of {insumoId, cantidad})
- Fecha de creación

**Operations**:
- CRUD similar to Insumos
- Auto-calculate material cost from linked insumos

### 3.3 Calculadora de Costos

**Inputs**:
- Receta (select or "Personalizada")
- Cantidad de velas (number)
- Mano de obra - horas totales (number)
- Costo por hora MXN (number)
- Overhead - porcentaje o monto fijo (toggle)
- Margen de ganancia (%)
- Costos adicionales (array: concepto, monto)

**Calculations**:
- Costo materiales = sum(insumo.cantidad * insumo.precioUnitario) * cantidad
- Costo mano de obra = horas * costoHora
- Overhead = totalCost * percentage OR fixedAmount
- Subtotal = materiales + manoDeObra + overhead + adicionales
- Margen = subtotal * (margen / 100)
- Precio venta = subtotal + margen
- Costo unitario = subtotal / cantidad

**Outputs Display**:
- Costo materiales (unit & total)
- Costo mano de obra (unit & total)
- Overhead (unit & total)
- Costos adicionales
- Subtotal
- Margen aplicado
- Precio de venta sugerido (unit & total)
- Porcentaje de margen real

## 4. Data Storage

- **Local Storage**: JSON-based persistence using localStorage
- **Initial Data**: Pre-loaded sample data for demonstration

## 5. Acceptance Criteria

1. ✅ Can add, edit, delete supplies (insumos)
2. ✅ Can import supplies from CSV file
3. ✅ Currency conversion works between MXN and USD
4. ✅ Can create, edit, delete candle recipes
5. ✅ Recipe cost auto-calculates from supply prices
6. ✅ Calculator computes complete cost breakdown
7. ✅ All prices display correctly in both currencies
8. ✅ UI is responsive and works on mobile
9. ✅ Data persists after page refresh (localStorage)
10. ✅ Clean, professional design matching candle craft aesthetic