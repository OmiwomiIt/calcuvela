'use client';

import { useApp } from '@/context/AppContext';
import MainLayout from '@/components/MainLayout';
import { Settings as SettingsIcon, DollarSign, Clock, Percent, Save } from 'lucide-react';
import { useState } from 'react';

export default function SettingsPage() {
  const { configuracion, updateConfiguracion } = useApp();
  
  const [formData, setFormData] = useState({
    tipoCambio: configuracion.tipoCambio,
    costoHoraDefault: configuracion.costoHoraDefault,
    overheadDefault: configuracion.overheadDefault,
    margenDefault: configuracion.margenDefault,
  });

  const handleSave = () => {
    updateConfiguracion(formData);
    alert('Configuración guardada correctamente');
  };

  const handleReset = () => {
    setFormData({
      tipoCambio: 17.5,
      costoHoraDefault: 50,
      overheadDefault: 10,
      margenDefault: 30,
    });
  };

  return (
    <MainLayout>
      <div className="page-header">
        <h1 className="page-title">Configuración</h1>
        <p className="page-subtitle">Personaliza los valores predeterminados</p>
      </div>

      <div className="max-w-2xl">
        <div className="card">
          <h2 className="text-lg font-bold mb-6 text-primary flex items-center gap-2">
            <SettingsIcon size={20} /> Valores Predeterminados
          </h2>
          
          <div className="form-grid">
            <div>
              <label className="label flex items-center gap-2">
                <DollarSign size={16} /> Tipo de Cambio (MXN por USD)
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                className="input"
                value={formData.tipoCambio}
                onChange={(e) => setFormData({ ...formData, tipoCambio: parseFloat(e.target.value) || 0 })}
              />
              <p className="text-xs text-secondary mt-1">
                Ejemplo: 17.50 = 1 USD = $17.50 MXN
              </p>
            </div>

            <div>
              <label className="label flex items-center gap-2">
                <Clock size={16} /> Costo por Hora de Mano de Obra (MXN)
              </label>
              <input
                type="number"
                min="0"
                className="input"
                value={formData.costoHoraDefault}
                onChange={(e) => setFormData({ ...formData, costoHoraDefault: parseFloat(e.target.value) || 0 })}
              />
            </div>

            <div>
              <label className="label flex items-center gap-2">
                <Percent size={16} /> Overhead Predeterminado (%)
              </label>
              <input
                type="number"
                min="0"
                max="100"
                className="input"
                value={formData.overheadDefault}
                onChange={(e) => setFormData({ ...formData, overheadDefault: parseFloat(e.target.value) || 0 })}
              />
              <p className="text-xs text-secondary mt-1">
                Porcentaje de costos indirectos (luz, agua, rentaua)
              </p>
            </div>

            <div>
              <label className="label flex items-center gap-2">
                <Percent size={16} /> Margen de Ganancia Predeterminado (%)
              </label>
              <input
                type="number"
                min="0"
                max="100"
                className="input"
                value={formData.margenDefault}
                onChange={(e) => setFormData({ ...formData, margenDefault: parseFloat(e.target.value) || 0 })}
              />
            </div>
          </div>

          <div className="flex gap-3 mt-8">
            <button className="btn btn-secondary flex-1" onClick={handleReset}>
              Restablecer Valores
            </button>
            <button className="btn btn-accent flex-1" onClick={handleSave}>
              <Save size={18} /> Guardar Configuración
            </button>
          </div>
        </div>

        <div className="card mt-6">
          <h2 className="text-lg font-bold mb-4 text-primary">Acerca de la App</h2>
          <div className="space-y-3 text-sm">
            <div className="flex justify-between">
              <span className="text-secondary">Versión:</span>
              <span>1.0.0</span>
            </div>
            <div className="flex justify-between">
              <span className="text-secondary">Tecnología:</span>
              <span>Next.js 15 + TypeScript + Tailwind</span>
            </div>
            <div className="flex justify-between">
              <span className="text-secondary">Almacenamiento:</span>
              <span>LocalStorage (navegador)</span>
            </div>
          </div>
          <div className="mt-4 p-4 bg-secondary rounded">
            <p className="text-sm text-secondary">
              <strong>Nota:</strong> Los datos se almacenan en tu navegador. 
              Si borras la caché o los datos del sitio, perderás la información. 
              Se recomienda exportar los insumos periódicamente.
            </p>
          </div>
        </div>
      </div>
    </MainLayout>
  );
}
