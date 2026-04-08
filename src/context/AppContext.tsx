'use client';

import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';
import { v4 as uuidv4 } from 'uuid';
import { Insumo, Receta, Configuracion } from '@/types';

interface AppState {
  insumos: Insumo[];
  recetas: Receta[];
  configuracion: Configuracion;
}

interface AppContextType extends AppState {
  addInsumo: (insumo: Omit<Insumo, 'id' | 'fechaCreacion' | 'fechaModificacion'>) => void;
  updateInsumo: (id: string, insumo: Partial<Insumo>) => void;
  deleteInsumo: (id: string) => void;
  importInsumos: (insumos: Insumo[]) => void;
  addReceta: (receta: Omit<Receta, 'id' | 'fechaCreacion'>) => void;
  updateReceta: (id: string, receta: Partial<Receta>) => void;
  deleteReceta: (id: string) => void;
  updateConfiguracion: (config: Partial<Configuracion>) => void;
  getInsumoById: (id: string) => Insumo | undefined;
}

const defaultConfig: Configuracion = {
  tipoCambio: 17.5,
  costoHoraDefault: 50,
  overheadDefault: 10,
  margenDefault: 30,
};

const defaultInsumos: Insumo[] = [
  {
    id: uuidv4(),
    nombre: 'Cera de Soja Premium',
    categoria: 'cera',
    unidad: 'kg',
    precioUnitarioMXN: 180,
    proveedor: 'Velasmx',
    notas: 'Cera natural premium',
    fechaCreacion: new Date().toISOString(),
    fechaModificacion: new Date().toISOString(),
  },
  {
    id: uuidv4(),
    nombre: 'Fragancia Vainilla',
    categoria: 'fragancia',
    unidad: 'ml',
    precioUnitarioMXN: 2.5,
    proveedor: 'AromasPlus',
    notas: 'Fragancia premium',
    fechaCreacion: new Date().toISOString(),
    fechaModificacion: new Date().toISOString(),
  },
  {
    id: uuidv4(),
    nombre: 'Mecha de Algodón',
    categoria: 'mecha',
    unidad: 'unidad',
    precioUnitarioMXN: 1.2,
    proveedor: 'Velasmx',
    notas: 'Mecha encerada',
    fechaCreacion: new Date().toISOString(),
    fechaModificacion: new Date().toISOString(),
  },
  {
    id: uuidv4(),
    nombre: 'Vaso de Vidrio 250ml',
    categoria: 'recipiente',
    unidad: 'unidad',
    precioUnitarioMXN: 15,
    proveedor: 'EnvasesElena',
    notas: 'Vaso transparente',
    fechaCreacion: new Date().toISOString(),
    fechaModificacion: new Date().toISOString(),
  },
  {
    id: uuidv4(),
    nombre: 'Etiqueta Adhesiva',
    categoria: 'empaque',
    unidad: 'unidad',
    precioUnitarioMXN: 2,
    proveedor: 'Impresiones rapid',
    notas: 'Etiqueta personalizada',
    fechaCreacion: new Date().toISOString(),
    fechaModificacion: new Date().toISOString(),
  },
];

const defaultRecetas: Receta[] = [
  {
    id: uuidv4(),
    nombre: 'Vela Vainilla Clásica',
    descripcion: 'Vela de soja con fragancia vainilla en vaso de vidrio',
    tipo: 'contenedor',
    pesoTotalCera: 200,
    porcentajeFragancia: 10,
    tipoMecha: 'Mecha encerada #6',
    insumoRecipienteId: '',
    color: '#F5E6D3',
    notasProceso: 'Fundir a 45°C, adicionar fragancia, verter a 40°C',
    insumos: [],
    fechaCreacion: new Date().toISOString(),
  },
];

const AppContext = createContext<AppContextType | undefined>(undefined);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [insumos, setInsumos] = useState<Insumo[]>([]);
  const [recetas, setRecetas] = useState<Receta[]>([]);
  const [configuracion, setConfiguracion] = useState<Configuracion>(defaultConfig);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      const storedInsumos = localStorage.getItem('calcuvelas_insumos');
      const storedRecetas = localStorage.getItem('calcuvelas_recetas');
      const storedConfig = localStorage.getItem('calcuvelas_config');

      setInsumos(storedInsumos ? JSON.parse(storedInsumos) : defaultInsumos);
      setRecetas(storedRecetas ? JSON.parse(storedRecetas) : defaultRecetas);
      setConfiguracion(storedConfig ? JSON.parse(storedConfig) : defaultConfig);
    }
  }, []);

  useEffect(() => {
    if (typeof window !== 'undefined' && insumos.length > 0) {
      localStorage.setItem('calcuvelas_insumos', JSON.stringify(insumos));
    }
  }, [insumos]);

  useEffect(() => {
    if (typeof window !== 'undefined' && recetas.length > 0) {
      localStorage.setItem('calcuvelas_recetas', JSON.stringify(recetas));
    }
  }, [recetas]);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      localStorage.setItem('calcuvelas_config', JSON.stringify(configuracion));
    }
  }, [configuracion]);

  const addInsumo = useCallback((insumo: Omit<Insumo, 'id' | 'fechaCreacion' | 'fechaModificacion'>) => {
    const newInsumo: Insumo = {
      ...insumo,
      id: uuidv4(),
      fechaCreacion: new Date().toISOString(),
      fechaModificacion: new Date().toISOString(),
    };
    setInsumos(prev => [...prev, newInsumo]);
  }, []);

  const updateInsumo = useCallback((id: string, insumo: Partial<Insumo>) => {
    setInsumos(prev => prev.map(i => 
      i.id === id ? { ...i, ...insumo, fechaModificacion: new Date().toISOString() } : i
    ));
  }, []);

  const deleteInsumo = useCallback((id: string) => {
    setInsumos(prev => prev.filter(i => i.id !== id));
  }, []);

  const importInsumos = useCallback((newInsumos: Insumo[]) => {
    setInsumos(prev => [...prev, ...newInsumos.map(i => ({
      ...i,
      id: uuidv4(),
      fechaCreacion: new Date().toISOString(),
      fechaModificacion: new Date().toISOString(),
    }))]);
  }, []);

  const addReceta = useCallback((receta: Omit<Receta, 'id' | 'fechaCreacion'>) => {
    const newReceta: Receta = {
      ...receta,
      id: uuidv4(),
      fechaCreacion: new Date().toISOString(),
    };
    setRecetas(prev => [...prev, newReceta]);
  }, []);

  const updateReceta = useCallback((id: string, receta: Partial<Receta>) => {
    setRecetas(prev => prev.map(r => 
      r.id === id ? { ...r, ...receta } : r
    ));
  }, []);

  const deleteReceta = useCallback((id: string) => {
    setRecetas(prev => prev.filter(r => r.id !== id));
  }, []);

  const updateConfiguracion = useCallback((config: Partial<Configuracion>) => {
    setConfiguracion(prev => ({ ...prev, ...config }));
  }, []);

  const getInsumoById = useCallback((id: string) => {
    return insumos.find(i => i.id === id);
  }, [insumos]);

  return (
    <AppContext.Provider value={{
      insumos,
      recetas,
      configuracion,
      addInsumo,
      updateInsumo,
      deleteInsumo,
      importInsumos,
      addReceta,
      updateReceta,
      deleteReceta,
      updateConfiguracion,
      getInsumoById,
    }}>
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within AppProvider');
  }
  return context;
}
