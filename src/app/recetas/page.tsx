'use client';

import { useState } from 'react';
import { useApp } from '@/context/AppContext';
import MainLayout from '@/components/MainLayout';
import { Receta, RecetaInsumo, TipoVela } from '@/types';
import { Plus, Edit2, Trash2, X, Search, Package } from 'lucide-react';

const tiposVela: TipoVela[] = ['contenedor', 'molde', 'votiva'];

export default function RecetasPage() {
  const { recetas, insumos, addReceta, updateReceta, deleteReceta, getInsumoById, configuracion } = useApp();
  const [showModal, setShowModal] = useState(false);
  const [editingReceta, setEditingReceta] = useState<Receta | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterTipo, setFilterTipo] = useState<TipoVela | ''>('');

  const [formData, setFormData] = useState({
    nombre: '',
    descripcion: '',
    tipo: 'contenedor' as TipoVela,
    pesoTotalCera: 0,
    porcentajeFragancia: 10,
    tipoMecha: '',
    insumoRecipienteId: '',
    color: '#F5E6D3',
    notasProceso: '',
    insumos: [] as RecetaInsumo[],
  });

  const filteredRecetas = recetas.filter(r => {
    const matchesSearch = r.nombre.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesTipo = !filterTipo || r.tipo === filterTipo;
    return matchesSearch && matchesTipo;
  });

  const calculateRecipeCost = (receta: Receta): number => {
    return receta.insumos.reduce((total, ri) => {
      const insumo = getInsumoById(ri.insumoId);
      if (!insumo) return total;
      
      let cantidadEnUnidad = ri.cantidad;
      if (insumo.unidad === 'kg' && ri.cantidad < 10) {
        cantidadEnUnidad = ri.cantidad * 1000;
      } else if (insumo.unidad === 'gramo') {
        cantidadEnUnidad = ri.cantidad / 1000;
      }
      
      return total + (cantidadEnUnidad * insumo.precioUnitarioMXN);
    }, 0);
  };

  const handleOpenModal = (receta?: Receta) => {
    if (receta) {
      setEditingReceta(receta);
      setFormData({
        nombre: receta.nombre,
        descripcion: receta.descripcion,
        tipo: receta.tipo,
        pesoTotalCera: receta.pesoTotalCera,
        porcentajeFragancia: receta.porcentajeFragancia,
        tipoMecha: receta.tipoMecha,
        insumoRecipienteId: receta.insumoRecipienteId,
        color: receta.color,
        notasProceso: receta.notasProceso,
        insumos: receta.insumos,
      });
    } else {
      setEditingReceta(null);
      setFormData({
        nombre: '',
        descripcion: '',
        tipo: 'contenedor',
        pesoTotalCera: 0,
        porcentajeFragancia: 10,
        tipoMecha: '',
        insumoRecipienteId: '',
        color: '#F5E6D3',
        notasProceso: '',
        insumos: [],
      });
    }
    setShowModal(true);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (editingReceta) {
      updateReceta(editingReceta.id, formData);
    } else {
      addReceta(formData);
    }
    setShowModal(false);
  };

  const handleDelete = (id: string) => {
    if (confirm('¿Estás seguro de eliminar esta receta?')) {
      deleteReceta(id);
    }
  };

  const addInsumoToRecipe = (insumoId: string) => {
    if (!insumoId) return;
    const exists = formData.insumos.find(i => i.insumoId === insumoId);
    if (exists) return;
    setFormData({
      ...formData,
      insumos: [...formData.insumos, { insumoId, cantidad: 1 }],
    });
  };

  const updateInsumoCantidad = (insumoId: string, cantidad: number) => {
    setFormData({
      ...formData,
      insumos: formData.insumos.map(i => 
        i.insumoId === insumoId ? { ...i, cantidad } : i
      ),
    });
  };

  const removeInsumo = (insumoId: string) => {
    setFormData({
      ...formData,
      insumos: formData.insumos.filter(i => i.insumoId !== insumoId),
    });
  };

  return (
    <MainLayout>
      <div className="page-header flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="page-title">Recetas de Velas</h1>
          <p className="page-subtitle">Crea y administra tus recetas</p>
        </div>
        <button className="btn btn-accent" onClick={() => handleOpenModal()}>
          <Plus size={18} /> Nueva Receta
        </button>
      </div>

      <div className="card mb-6">
        <div className="flex flex-col md:flex-row gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-secondary" size={18} />
            <input
              type="text"
              placeholder="Buscar recetas..."
              className="input pl-10"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          <select
            className="select w-full md:w-48"
            value={filterTipo}
            onChange={(e) => setFilterTipo(e.target.value as TipoVela | '')}
          >
            <option value="">Todos los tipos</option>
            {tiposVela.map(t => (
              <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredRecetas.length === 0 ? (
          <div className="card col-span-full text-center py-12">
            <Package className="mx-auto mb-4 text-secondary" size={48} />
            <p className="text-secondary">No hay recetas registradas</p>
            <button className="btn btn-accent mt-4" onClick={() => handleOpenModal()}>
              <Plus size={18} /> Crear primera receta
            </button>
          </div>
        ) : (
          filteredRecetas.map(receta => {
            const costo = calculateRecipeCost(receta);
            return (
              <div key={receta.id} className="card hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between mb-3">
                  <div>
                    <h3 className="font-bold text-lg text-primary">{receta.nombre}</h3>
                    <span className="badge badge-otros capitalize">{receta.tipo}</span>
                  </div>
                  <div className="flex gap-1">
                    <button
                      className="p-2 hover:bg-secondary rounded"
                      onClick={() => handleOpenModal(receta)}
                    >
                      <Edit2 size={16} className="text-primary" />
                    </button>
                    <button
                      className="p-2 hover:bg-red-50 rounded"
                      onClick={() => handleDelete(receta.id)}
                    >
                      <Trash2 size={16} className="text-error" />
                    </button>
                  </div>
                </div>
                
                <p className="text-sm text-secondary mb-4 line-clamp-2">
                  {receta.descripcion || 'Sin descripción'}
                </p>
                
                <div className="grid grid-cols-2 gap-3 text-sm">
                  <div>
                    <span className="text-secondary">Peso cera:</span>
                    <p className="font-medium">{receta.pesoTotalCera}g</p>
                  </div>
                  <div>
                    <span className="text-secondary">Fragancia:</span>
                    <p className="font-medium">{receta.porcentajeFragancia}%</p>
                  </div>
                  <div>
                    <span className="text-secondary">Mecha:</span>
                    <p className="font-medium">{receta.tipoMecha || '-'}</p>
                  </div>
                  <div>
                    <span className="text-secondary">Costo material:</span>
                    <p className="font-medium text-success">${costo.toFixed(2)}</p>
                  </div>
                </div>
                
                {receta.color && (
                  <div className="mt-3 flex items-center gap-2">
                    <span className="text-sm text-secondary">Color:</span>
                    <div
                      className="w-6 h-6 rounded border"
                      style={{ backgroundColor: receta.color }}
                    />
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal max-w-2xl" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h2 className="modal-title">
                {editingReceta ? 'Editar Receta' : 'Nueva Receta'}
              </h2>
              <button className="p-2 hover:bg-secondary rounded" onClick={() => setShowModal(false)}>
                <X size={20} />
              </button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="form-grid">
                <div className="form-row">
                  <div>
                    <label className="label">Nombre *</label>
                    <input
                      type="text"
                      className="input"
                      value={formData.nombre}
                      onChange={(e) => setFormData({ ...formData, nombre: e.target.value })}
                      required
                    />
                  </div>
                  <div>
                    <label className="label">Tipo de Vela *</label>
                    <select
                      className="select"
                      value={formData.tipo}
                      onChange={(e) => setFormData({ ...formData, tipo: e.target.value as TipoVela })}
                    >
                      {tiposVela.map(t => (
                        <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>
                      ))}
                    </select>
                  </div>
                </div>
                
                <div>
                  <label className="label">Descripción</label>
                  <textarea
                    className="input"
                    rows={2}
                    value={formData.descripcion}
                    onChange={(e) => setFormData({ ...formData, descripcion: e.target.value })}
                  />
                </div>
                
                <div className="form-row">
                  <div>
                    <label className="label">Peso Total Cera (g) *</label>
                    <input
                      type="number"
                      min="0"
                      className="input"
                      value={formData.pesoTotalCera}
                      onChange={(e) => setFormData({ ...formData, pesoTotalCera: parseFloat(e.target.value) || 0 })}
                      required
                    />
                  </div>
                  <div>
                    <label className="label">% Fragancia</label>
                    <input
                      type="number"
                      min="0"
                      max="100"
                      className="input"
                      value={formData.porcentajeFragancia}
                      onChange={(e) => setFormData({ ...formData, porcentajeFragancia: parseFloat(e.target.value) || 0 })}
                    />
                  </div>
                </div>
                
                <div className="form-row">
                  <div>
                    <label className="label">Tipo de Mecha</label>
                    <input
                      type="text"
                      className="input"
                      value={formData.tipoMecha}
                      onChange={(e) => setFormData({ ...formData, tipoMecha: e.target.value })}
                      placeholder="ej: Mecha #6"
                    />
                  </div>
                  <div>
                    <label className="label">Color</label>
                    <input
                      type="color"
                      className="input h-10 p-1 cursor-pointer"
                      value={formData.color}
                      onChange={(e) => setFormData({ ...formData, color: e.target.value })}
                    />
                  </div>
                </div>
                
                <div>
                  <label className="label">Notas de Proceso</label>
                  <textarea
                    className="input"
                    rows={2}
                    value={formData.notasProceso}
                    onChange={(e) => setFormData({ ...formData, notasProceso: e.target.value })}
                    placeholder="Instrucciones de elaboración..."
                  />
                </div>
                
                <div>
                  <label className="label">Insumos de la Receta</label>
                  <select
                    className="select mb-3"
                    value=""
                    onChange={(e) => {
                      addInsumoToRecipe(e.target.value);
                      e.target.value = '';
                    }}
                  >
                    <option value="">Agregar insumo...</option>
                    {insumos.map(i => (
                      <option key={i.id} value={i.id}>{i.nombre} (${i.precioUnitarioMXN}/{i.unidad})</option>
                    ))}
                  </select>
                  
                  {formData.insumos.length > 0 && (
                    <div className="space-y-2">
                      {formData.insumos.map(ri => {
                        const insumo = getInsumoById(ri.insumoId);
                        if (!insumo) return null;
                        return (
                          <div key={ri.insumoId} className="flex items-center gap-3 p-3 bg-secondary rounded">
                            <span className="flex-1">{insumo.nombre}</span>
                            <input
                              type="number"
                              min="0.01"
                              step="0.01"
                              className="input w-24"
                              value={ri.cantidad}
                              onChange={(e) => updateInsumoCantidad(ri.insumoId, parseFloat(e.target.value) || 0)}
                            />
                            <span className="text-sm text-secondary">{insumo.unidad}</span>
                            <button
                              type="button"
                              className="p-1 hover:bg-red-50 rounded"
                              onClick={() => removeInsumo(ri.insumoId)}
                            >
                              <X size={16} className="text-error" />
                            </button>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              </div>
              
              <div className="flex gap-3 mt-6">
                <button type="button" className="btn btn-secondary flex-1" onClick={() => setShowModal(false)}>
                  Cancelar
                </button>
                <button type="submit" className="btn btn-accent flex-1">
                  {editingReceta ? 'Guardar Cambios' : 'Crear Receta'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </MainLayout>
  );
}
