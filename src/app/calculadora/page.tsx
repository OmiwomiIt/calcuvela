'use client';

import { useState, useMemo } from 'react';
import { useApp } from '@/context/AppContext';
import MainLayout from '@/components/MainLayout';
import { Receta, CostoAdicional } from '@/types';
import { Calculator, Plus, X, TrendingUp, DollarSign, Package, Clock, Percent } from 'lucide-react';

export default function CalculadoraPage() {
  const { recetas, getInsumoById, configuracion } = useApp();
  
  const [selectedRecetaId, setSelectedRecetaId] = useState<string>('');
  const [cantidad, setCantidad] = useState<number>(1);
  const [horasTotales, setHorasTotales] = useState<number>(1);
  const [costoHora, setCostoHora] = useState<number>(configuracion.costoHoraDefault);
  const [overheadTipo, setOverheadTipo] = useState<'porcentaje' | 'monto'>('porcentaje');
  const [overheadValor, setOverheadValor] = useState<number>(configuracion.overheadDefault);
  const [margen, setMargen] = useState<number>(configuracion.margenDefault);
  const [costosAdicionales, setCostosAdicionales] = useState<CostoAdicional[]>([]);

  const [customInsumos, setCustomInsumos] = useState<{ nombre: string; cantidad: number; unidad: string; precioUnitario: number }[]>([
    { nombre: 'Cera de Soja', cantidad: 200, unidad: 'gramo', precioUnitario: 0.18 },
  ]);

  const addCostoAdicional = () => {
    setCostosAdicionales([...costosAdicionales, { concepto: '', monto: 0 }]);
  };

  const updateCostoAdicional = (index: number, field: keyof CostoAdicional, value: string | number) => {
    setCostosAdicionales(costosAdicionales.map((c, i) => 
      i === index ? { ...c, [field]: value } : c
    ));
  };

  const removeCostoAdicional = (index: number) => {
    setCostosAdicionales(costosAdicionales.filter((_, i) => i !== index));
  };

  const addCustomInsumo = () => {
    setCustomInsumos([...customInsumos, { nombre: '', cantidad: 1, unidad: 'gramo', precioUnitario: 0 }]);
  };

  const updateCustomInsumo = (index: number, field: string, value: string | number) => {
    setCustomInsumos(customInsumos.map((insumo, i) => 
      i === index ? { ...insumo, [field]: value } : insumo
    ));
  };

  const removeCustomInsumo = (index: number) => {
    setCustomInsumos(customInsumos.filter((_, i) => i !== index));
  };

  const calcularCostos = useMemo(() => {
    let costoMateriales = 0;
    let costoMaterialesUnitario = 0;

    if (selectedRecetaId && selectedRecetaId !== 'personalizada') {
      const receta = recetas.find(r => r.id === selectedRecetaId);
      if (receta) {
        costoMateriales = receta.insumos.reduce((total, ri) => {
          const insumo = getInsumoById(ri.insumoId);
          if (!insumo) return total;
          return total + (ri.cantidad * insumo.precioUnitarioMXN);
        }, 0);
        costoMaterialesUnitario = costoMateriales;
      }
    } else {
      costoMateriales = customInsumos.reduce((total, insumo) => {
        return total + (insumo.cantidad * insumo.precioUnitario);
      }, 0);
      costoMaterialesUnitario = costoMateriales;
    }

    const costoManoObra = horasTotales * costoHora;
    const costoManoObraUnitario = costoManoObra / cantidad;

    let overhead = 0;
    if (overheadTipo === 'porcentaje') {
      const subtotalBase = costoMateriales + costoManoObra;
      overhead = subtotalBase * (overheadValor / 100);
    } else {
      overhead = overheadValor;
    }
    const overheadUnitario = overhead / cantidad;

    const adicionales = costosAdicionales.reduce((sum, c) => sum + c.monto, 0);
    const adicionalesUnitario = adicionales / cantidad;

    const subtotal = costoMateriales + costoManoObra + overhead + adicionales;
    const subtotalUnitario = subtotal / cantidad;

    const margenMonto = subtotal * (margen / 100);
    const margenUnitario = margenMonto / cantidad;

    const precioVentaTotal = subtotal + margenMonto;
    const precioVentaUnitario = subtotalUnitario + margenUnitario;

    const margenReal = subtotal > 0 ? ((precioVentaUnitario - subtotalUnitario) / precioVentaUnitario) * 100 : 0;

    return {
      costoMateriales,
      costoMaterialesUnitario,
      costoManoObra,
      costoManoObraUnitario,
      overhead,
      overheadUnitario,
      adicionales,
      adicionalesUnitario,
      subtotal,
      subtotalUnitario,
      margenMonto,
      margenUnitario,
      precioVentaTotal,
      precioVentaUnitario,
      margenReal,
    };
  }, [selectedRecetaId, cantidad, horasTotales, costoHora, overheadTipo, overheadValor, margen, 
      costosAdicionales, customInsumos, recetas, getInsumoById]);

  return (
    <MainLayout>
      <div className="page-header">
        <h1 className="page-title">Calculadora de Costos</h1>
        <p className="page-subtitle">Calcula el costo de producción y precio de venta</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="card">
            <h2 className="text-lg font-bold mb-4 text-primary flex items-center gap-2">
              <Package size={20} /> Configuración Base
            </h2>
            
            <div className="form-grid">
              <div>
                <label className="label">Seleccionar Receta</label>
                <select
                  className="select"
                  value={selectedRecetaId}
                  onChange={(e) => setSelectedRecetaId(e.target.value)}
                >
                  <option value="">Selecciona una receta...</option>
                  <option value="personalizada">Crear personalizada</option>
                  {recetas.map(r => (
                    <option key={r.id} value={r.id}>{r.nombre}</option>
                  ))}
                </select>
              </div>

              <div className="form-row">
                <div>
                  <label className="label">Cantidad de Velas</label>
                  <input
                    type="number"
                    min="1"
                    className="input"
                    value={cantidad}
                    onChange={(e) => setCantidad(parseInt(e.target.value) || 1)}
                  />
                </div>
                <div>
                  <label className="label">Horas Totales del Batch</label>
                  <input
                    type="number"
                    min="0"
                    step="0.5"
                    className="input"
                    value={horasTotales}
                    onChange={(e) => setHorasTotales(parseFloat(e.target.value) || 0)}
                  />
                </div>
              </div>

              <div className="form-row">
                <div>
                  <label className="label">Costo por Hora (MXN)</label>
                  <input
                    type="number"
                    min="0"
                    className="input"
                    value={costoHora}
                    onChange={(e) => setCostoHora(parseFloat(e.target.value) || 0)}
                  />
                </div>
                <div>
                  <label className="label">Overhead</label>
                  <div className="flex gap-2">
                    <select
                      className="select w-32"
                      value={overheadTipo}
                      onChange={(e) => setOverheadTipo(e.target.value as 'porcentaje' | 'monto')}
                    >
                      <option value="porcentaje">%</option>
                      <option value="monto">Monto</option>
                    </select>
                    <input
                      type="number"
                      min="0"
                      className="input flex-1"
                      value={overheadValor}
                      onChange={(e) => setOverheadValor(parseFloat(e.target.value) || 0)}
                    />
                  </div>
                </div>
              </div>

              <div>
                <label className="label">Margen de Ganancia (%)</label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  className="input"
                  value={margen}
                  onChange={(e) => setMargen(parseFloat(e.target.value) || 0)}
                />
              </div>
            </div>
          </div>

          {selectedRecetaId === 'personalizada' && (
            <div className="card">
              <h2 className="text-lg font-bold mb-4 text-primary">Materiales Personalizados</h2>
              <div className="space-y-3">
                {customInsumos.map((insumo, index) => (
                  <div key={index} className="flex items-center gap-3 p-3 bg-secondary rounded">
                    <input
                      type="text"
                      placeholder="Nombre"
                      className="input flex-1"
                      value={insumo.nombre}
                      onChange={(e) => updateCustomInsumo(index, 'nombre', e.target.value)}
                    />
                    <input
                      type="number"
                      placeholder="Cantidad"
                      className="input w-24"
                      value={insumo.cantidad}
                      onChange={(e) => updateCustomInsumo(index, 'cantidad', parseFloat(e.target.value) || 0)}
                    />
                    <select
                      className="select w-24"
                      value={insumo.unidad}
                      onChange={(e) => updateCustomInsumo(index, 'unidad', e.target.value)}
                    >
                      <option value="gramo">g</option>
                      <option value="ml">ml</option>
                      <option value="unidad">und</option>
                    </select>
                    <input
                      type="number"
                      placeholder="Precio"
                      className="input w-24"
                      value={insumo.precioUnitario}
                      onChange={(e) => updateCustomInsumo(index, 'precioUnitario', parseFloat(e.target.value) || 0)}
                    />
                    <button
                      className="p-2 hover:bg-red-50 rounded"
                      onClick={() => removeCustomInsumo(index)}
                    >
                      <X size={16} className="text-error" />
                    </button>
                  </div>
                ))}
                <button className="btn btn-secondary" onClick={addCustomInsumo}>
                  <Plus size={18} /> Agregar Material
                </button>
              </div>
            </div>
          )}

          <div className="card">
            <h2 className="text-lg font-bold mb-4 text-primary">Costos Adicionales</h2>
            <div className="space-y-3">
              {costosAdicionales.map((costo, index) => (
                <div key={index} className="flex items-center gap-3 p-3 bg-secondary rounded">
                  <input
                    type="text"
                    placeholder="Concepto"
                    className="input flex-1"
                    value={costo.concepto}
                    onChange={(e) => updateCostoAdicional(index, 'concepto', e.target.value)}
                  />
                  <input
                    type="number"
                    placeholder="Monto"
                    className="input w-32"
                    value={costo.monto}
                    onChange={(e) => updateCostoAdicional(index, 'monto', parseFloat(e.target.value) || 0)}
                  />
                  <button
                    className="p-2 hover:bg-red-50 rounded"
                    onClick={() => removeCostoAdicional(index)}
                  >
                    <X size={16} className="text-error" />
                  </button>
                </div>
              ))}
              <button className="btn btn-secondary" onClick={addCostoAdicional}>
                <Plus size={18} /> Agregar Costo
              </button>
            </div>
          </div>
        </div>

        <div className="space-y-6">
          <div className="card bg-primary text-white">
            <h2 className="text-lg font-bold mb-4 flex items-center gap-2">
              <Calculator size={20} /> Resultados
            </h2>
            
            <div className="space-y-4">
              <div className="p-3 bg-white/10 rounded">
                <div className="flex justify-between text-sm opacity-80">
                  <span>Costo Materiales</span>
                </div>
                <div className="flex justify-between text-xl font-bold">
                  <span>${calcularCostos.costoMateriales.toFixed(2)}</span>
                  <span className="text-sm opacity-70">(${calcularCostos.costoMaterialesUnitario.toFixed(2)} / vela)</span>
                </div>
              </div>

              <div className="p-3 bg-white/10 rounded">
                <div className="flex justify-between text-sm opacity-80">
                  <span className="flex items-center gap-1"><Clock size={14} /> Mano de Obra</span>
                </div>
                <div className="flex justify-between text-xl font-bold">
                  <span>${calcularCostos.costoManoObra.toFixed(2)}</span>
                  <span className="text-sm opacity-70">(${calcularCostos.costoManoObraUnitario.toFixed(2)} / vela)</span>
                </div>
              </div>

              <div className="p-3 bg-white/10 rounded">
                <div className="flex justify-between text-sm opacity-80">
                  <span>Overhead</span>
                </div>
                <div className="flex justify-between text-xl font-bold">
                  <span>${calcularCostos.overhead.toFixed(2)}</span>
                  <span className="text-sm opacity-70">(${calcularCostos.overheadUnitario.toFixed(2)} / vela)</span>
                </div>
              </div>

              <div className="p-3 bg-white/10 rounded">
                <div className="flex justify-between text-sm opacity-80">
                  <span>Costos Adicionales</span>
                </div>
                <div className="flex justify-between text-xl font-bold">
                  <span>${calcularCostos.adicionales.toFixed(2)}</span>
                  <span className="text-sm opacity-70">(${calcularCostos.adicionalesUnitario.toFixed(2)} / vela)</span>
                </div>
              </div>

              <div className="border-t border-white/20 pt-4">
                <div className="flex justify-between">
                  <span className="font-medium">Subtotal</span>
                  <span className="font-bold">${calcularCostos.subtotal.toFixed(2)}</span>
                </div>
                <div className="flex justify-between text-sm opacity-80 mt-1">
                  <span>Costo unitario</span>
                  <span>${calcularCostos.subtotalUnitario.toFixed(2)}</span>
                </div>
              </div>

              <div className="p-4 bg-accent rounded-lg text-primary">
                <div className="flex items-center gap-2 mb-2">
                  <TrendingUp size={20} />
                  <span className="font-bold">Precio de Venta Sugerido</span>
                </div>
                <div className="text-3xl font-bold">${calcularCostos.precioVentaUnitario.toFixed(2)}</div>
                <div className="text-sm opacity-80">por vela</div>
                <div className="text-lg font-bold mt-2 border-t border-primary/20 pt-2">
                  ${calcularCostos.precioVentaTotal.toFixed(2)} total ({cantidad} velas)
                </div>
              </div>

              <div className="flex items-center justify-between text-sm">
                <span className="flex items-center gap-1"><Percent size={14} /> Margen Real:</span>
                <span className="font-bold text-accent">{calcularCostos.margenReal.toFixed(1)}%</span>
              </div>
            </div>
          </div>

          <div className="card">
            <h2 className="text-lg font-bold mb-4 text-primary flex items-center gap-2">
              <DollarSign size={20} /> Conversión de Divisas
            </h2>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-secondary">Precio Unitario MXN:</span>
                <span className="font-bold">${calcularCostos.precioVentaUnitario.toFixed(2)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-secondary">Precio Unitario USD:</span>
                <span className="font-bold text-success">
                  ${(calcularCostos.precioVentaUnitario / configuracion.tipoCambio).toFixed(2)}
                </span>
              </div>
              <div className="flex justify-between border-t pt-3">
                <span className="text-secondary">Precio Lote MXN:</span>
                <span className="font-bold">${calcularCostos.precioVentaTotal.toFixed(2)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-secondary">Precio Lote USD:</span>
                <span className="font-bold text-success">
                  ${(calcularCostos.precioVentaTotal / configuracion.tipoCambio).toFixed(2)}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </MainLayout>
  );
}
