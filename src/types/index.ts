export type Categoria = 'cera' | 'fragancia' | 'mecha' | 'recipiente' | 'empaque' | 'otros';
export type Unidad = 'kg' | 'gramo' | 'unidad' | 'ml' | 'paquete';
export type TipoVela = 'contenedor' | 'molde' | 'votiva';

export interface Insumo {
  id: string;
  nombre: string;
  categoria: Categoria;
  unidad: Unidad;
  precioUnitarioMXN: number;
  proveedor: string;
  notas: string;
  fechaCreacion: string;
  fechaModificacion: string;
}

export interface RecetaInsumo {
  insumoId: string;
  cantidad: number;
}

export interface Receta {
  id: string;
  nombre: string;
  descripcion: string;
  tipo: TipoVela;
  pesoTotalCera: number;
  porcentajeFragancia: number;
  tipoMecha: string;
  insumoRecipienteId: string;
  color: string;
  notasProceso: string;
  insumos: RecetaInsumo[];
  fechaCreacion: string;
}

export interface CostoAdicional {
  concepto: string;
  monto: number;
}

export interface Configuracion {
  tipoCambio: number;
  costoHoraDefault: number;
  overheadDefault: number;
  margenDefault: number;
}
