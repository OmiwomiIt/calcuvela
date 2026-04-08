'use client';

import { useApp } from '@/context/AppContext';
import MainLayout from '@/components/MainLayout';
import { Package, BookOpen, Calculator, DollarSign } from 'lucide-react';

export default function Dashboard() {
  const { insumos, recetas, configuracion } = useApp();

  const totalInsumos = insumos.length;
  const totalRecetas = recetas.length;
  
  const getInsumosPorCategoria = () => {
    const categorias = ['cera', 'fragancia', 'mecha', 'recipiente', 'empaque', 'otros'];
    return categorias.map(cat => ({
      categoria: cat,
      count: insumos.filter(i => i.categoria === cat).length,
    }));
  };

  return (
    <MainLayout>
      <div className="page-header">
        <h1 className="page-title">Dashboard</h1>
        <p className="page-subtitle">Resumen de tu negocio de velas artesanales</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="stat-card">
          <div className="flex items-center gap-3 mb-3">
            <div className="p-2 bg-secondary rounded-lg">
              <Package className="text-primary" size={20} />
            </div>
            <span className="text-sm text-secondary">Total Insumos</span>
          </div>
          <div className="stat-value">{totalInsumos}</div>
          <div className="stat-label">artículos registrados</div>
        </div>

        <div className="stat-card">
          <div className="flex items-center gap-3 mb-3">
            <div className="p-2 bg-secondary rounded-lg">
              <BookOpen className="text-primary" size={20} />
            </div>
            <span className="text-sm text-secondary">Recetas</span>
          </div>
          <div className="stat-value">{totalRecetas}</div>
          <div className="stat-label">recetas creadas</div>
        </div>

        <div className="stat-card">
          <div className="flex items-center gap-3 mb-3">
            <div className="p-2 bg-secondary rounded-lg">
              <DollarSign className="text-primary" size={20} />
            </div>
            <span className="text-sm text-secondary">Tipo de Cambio</span>
          </div>
          <div className="stat-value">${configuracion.tipoCambio.toFixed(2)}</div>
          <div className="stat-label">MXN por USD</div>
        </div>

        <div className="stat-card">
          <div className="flex items-center gap-3 mb-3">
            <div className="p-2 bg-secondary rounded-lg">
              <Calculator className="text-primary" size={20} />
            </div>
            <span className="text-sm text-secondary">Costo Hora</span>
          </div>
          <div className="stat-value">${configuracion.costoHoraDefault}</div>
          <div className="stat-label">mano de obra</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-bold mb-4 text-primary">Insumos por Categoría</h2>
          <div className="space-y-3">
            {getInsumosPorCategoria().map(({ categoria, count }) => (
              <div key={categoria} className="flex items-center justify-between">
                <span className="capitalize">{categoria}</span>
                <span className={`badge badge-${categoria}`}>{count}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h2 className="text-lg font-bold mb-4 text-primary">Configuración Actual</h2>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-secondary">Tipo de Cambio:</span>
              <span className="font-medium">${configuracion.tipoCambio} MXN/USD</span>
            </div>
            <div className="flex justify-between">
              <span className="text-secondary">Costo por Hora:</span>
              <span className="font-medium">${configuracion.costoHoraDefault} MXN</span>
            </div>
            <div className="flex justify-between">
              <span className="text-secondary">Overhead:</span>
              <span className="font-medium">{configuracion.overheadDefault}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-secondary">Margen Default:</span>
              <span className="font-medium">{configuracion.margenDefault}%</span>
            </div>
          </div>
        </div>
      </div>
    </MainLayout>
  );
}
