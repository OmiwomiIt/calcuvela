'use client';

import { useState, useRef } from 'react';
import { useApp } from '@/context/AppContext';
import MainLayout from '@/components/MainLayout';
import { Insumo, Categoria, Unidad } from '@/types';
import { Plus, Edit2, Trash2, Upload, Download, X, Search } from 'lucide-react';

const categorias: Categoria[] = ['cera', 'fragancia', 'mecha', 'recipiente', 'empaque', 'otros'];
const unidades: Unidad[] = ['kg', 'gramo', 'unidad', 'ml', 'paquete'];

export default function InsumosPage() {
  const { insumos, addInsumo, updateInsumo, deleteInsumo, importInsumos, configuracion } = useApp();
  const [showModal, setShowModal] = useState(false);
  const [editingInsumo, setEditingInsumo] = useState<Insumo | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterCategoria, setFilterCategoria] = useState<Categoria | ''>('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [formData, setFormData] = useState({
    nombre: '',
    categoria: 'cera' as Categoria,
    unidad: 'kg' as Unidad,
    precioUnitarioMXN: 0,
    proveedor: '',
    notas: '',
  });

  const filteredInsumos = insumos.filter(i => {
    const matchesSearch = i.nombre.toLowerCase().includes(searchTerm.toLowerCase()) ||
      i.proveedor.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesCategoria = !filterCategoria || i.categoria === filterCategoria;
    return matchesSearch && matchesCategoria;
  });

  const handleOpenModal = (insumo?: Insumo) => {
    if (insumo) {
      setEditingInsumo(insumo);
      setFormData({
        nombre: insumo.nombre,
        categoria: insumo.categoria,
        unidad: insumo.unidad,
        precioUnitarioMXN: insumo.precioUnitarioMXN,
        proveedor: insumo.proveedor,
        notas: insumo.notas,
      });
    } else {
      setEditingInsumo(null);
      setFormData({
        nombre: '',
        categoria: 'cera',
        unidad: 'kg',
        precioUnitarioMXN: 0,
        proveedor: '',
        notas: '',
      });
    }
    setShowModal(true);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (editingInsumo) {
      updateInsumo(editingInsumo.id, formData);
    } else {
      addInsumo(formData);
    }
    setShowModal(false);
  };

  const handleDelete = (id: string) => {
    if (confirm('¿Estás seguro de eliminar este insumo?')) {
      deleteInsumo(id);
    }
  };

  const handleCSVImport = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const text = event.target?.result as string;
      const lines = text.split('\n');
      const headers = lines[0].split(',').map(h => h.trim().toLowerCase());
      
      const newInsumos: Insumo[] = [];
      
      for (let i = 1; i < lines.length; i++) {
        const values = lines[i].split(',').map(v => v.trim());
        if (values.length < 4) continue;
        
        const insumo: Insumo = {
          id: '',
          nombre: values[headers.indexOf('nombre')] || values[0],
          categoria: (values[headers.indexOf('categoria')] || values[1]) as Categoria,
          unidad: (values[headers.indexOf('unidad')] || values[2]) as Unidad,
          precioUnitarioMXN: parseFloat(values[headers.indexOf('precio')] || values[3]) || 0,
          proveedor: values[headers.indexOf('proveedor')] || values[4] || '',
          notas: values[headers.indexOf('notas')] || values[5] || '',
          fechaCreacion: new Date().toISOString(),
          fechaModificacion: new Date().toISOString(),
        };
        newInsumos.push(insumo);
      }
      
      importInsumos(newInsumos);
      alert(`Se importaron ${newInsumos.length} insumos`);
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  const exportCSV = () => {
    const headers = 'nombre,categoria,unidad,precio,proveedor,notas';
    const rows = insumos.map(i => 
      `${i.nombre},${i.categoria},${i.unidad},${i.precioUnitarioMXN},${i.proveedor},${i.notas}`
    );
    const csv = [headers, ...rows].join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'insumos.csv';
    a.click();
  };

  const convertToUSD = (mxn: number) => (mxn / configuracion.tipoCambio).toFixed(2);

  return (
    <MainLayout>
      <div className="page-header flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="page-title">Gestión de Insumos</h1>
          <p className="page-subtitle">Administra tu inventario de materiales</p>
        </div>
        <div className="flex gap-2">
          <input
            type="file"
            ref={fileInputRef}
            accept=".csv"
            onChange={handleCSVImport}
            className="hidden"
          />
          <button className="btn btn-secondary" onClick={() => fileInputRef.current?.click()}>
            <Upload size={18} /> Importar CSV
          </button>
          <button className="btn btn-secondary" onClick={exportCSV}>
            <Download size={18} /> Exportar
          </button>
          <button className="btn btn-accent" onClick={() => handleOpenModal()}>
            <Plus size={18} /> Nuevo Insumo
          </button>
        </div>
      </div>

      <div className="card mb-6">
        <div className="flex flex-col md:flex-row gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-secondary" size={18} />
            <input
              type="text"
              placeholder="Buscar insumos..."
              className="input pl-10"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          <select
            className="select w-full md:w-48"
            value={filterCategoria}
            onChange={(e) => setFilterCategoria(e.target.value as Categoria | '')}
          >
            <option value="">Todas las categorías</option>
            {categorias.map(c => (
              <option key={c} value={c}>{c.charAt(0).toUpperCase() + c.slice(1)}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Nombre</th>
                <th>Categoría</th>
                <th>Unidad</th>
                <th>Precio MXN</th>
                <th>Precio USD</th>
                <th>Proveedor</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {filteredInsumos.length === 0 ? (
                <tr>
                  <td colSpan={7} className="text-center py-8 text-secondary">
                    No hay insumos registrados
                  </td>
                </tr>
              ) : (
                filteredInsumos.map(insumo => (
                  <tr key={insumo.id}>
                    <td className="font-medium">{insumo.nombre}</td>
                    <td><span className={`badge badge-${insumo.categoria}`}>{insumo.categoria}</span></td>
                    <td>{insumo.unidad}</td>
                    <td className="currency-display">${insumo.precioUnitarioMXN.toFixed(2)}</td>
                    <td className="currency-display">${convertToUSD(insumo.precioUnitarioMXN)}</td>
                    <td>{insumo.proveedor || '-'}</td>
                    <td>
                      <div className="flex gap-2">
                        <button
                          className="p-2 hover:bg-secondary rounded transition-colors"
                          onClick={() => handleOpenModal(insumo)}
                        >
                          <Edit2 size={16} className="text-primary" />
                        </button>
                        <button
                          className="p-2 hover:bg-red-50 rounded transition-colors"
                          onClick={() => handleDelete(insumo.id)}
                        >
                          <Trash2 size={16} className="text-error" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h2 className="modal-title">
                {editingInsumo ? 'Editar Insumo' : 'Nuevo Insumo'}
              </h2>
              <button className="p-2 hover:bg-secondary rounded" onClick={() => setShowModal(false)}>
                <X size={20} />
              </button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="form-grid">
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
                <div className="form-row">
                  <div>
                    <label className="label">Categoría *</label>
                    <select
                      className="select"
                      value={formData.categoria}
                      onChange={(e) => setFormData({ ...formData, categoria: e.target.value as Categoria })}
                    >
                      {categorias.map(c => (
                        <option key={c} value={c}>{c.charAt(0).toUpperCase() + c.slice(1)}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="label">Unidad *</label>
                    <select
                      className="select"
                      value={formData.unidad}
                      onChange={(e) => setFormData({ ...formData, unidad: e.target.value as Unidad })}
                    >
                      {unidades.map(u => (
                        <option key={u} value={u}>{u}</option>
                      ))}
                    </select>
                  </div>
                </div>
                <div>
                  <label className="label">Precio Unitario MXN *</label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    className="input"
                    value={formData.precioUnitarioMXN}
                    onChange={(e) => setFormData({ ...formData, precioUnitarioMXN: parseFloat(e.target.value) || 0 })}
                    required
                  />
                </div>
                <div>
                  <label className="label">Proveedor</label>
                  <input
                    type="text"
                    className="input"
                    value={formData.proveedor}
                    onChange={(e) => setFormData({ ...formData, proveedor: e.target.value })}
                  />
                </div>
                <div>
                  <label className="label">Notas</label>
                  <textarea
                    className="input"
                    rows={3}
                    value={formData.notas}
                    onChange={(e) => setFormData({ ...formData, notas: e.target.value })}
                  />
                </div>
              </div>
              <div className="flex gap-3 mt-6">
                <button type="button" className="btn btn-secondary flex-1" onClick={() => setShowModal(false)}>
                  Cancelar
                </button>
                <button type="submit" className="btn btn-accent flex-1">
                  {editingInsumo ? 'Guardar Cambios' : 'Crear Insumo'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </MainLayout>
  );
}
