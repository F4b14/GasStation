import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

const BASE_URL ='http://localhost:8000';

export interface Station {
  id: string;
  compania: string;
  direccion: string;
  comuna: string;
  region: string;
  latitud: number;
  longitud: number;
  producto: string;
  distancia_lineal: number;
  precio_producto: number;
  tienda: { codigo: string; nombre: string; tipo: string } | null;
  tiene_tienda: boolean;
}

export interface StationBasic {
  id: string;
  compania: string;
  direccion: string;
  comuna: string;
  region: string;
  latitud: number;
  longitud: number;
  tiene_tienda: boolean;
  productos: { [k: string]: number };
}

export interface StationResponse {
  success: boolean;
  data: Station;
}

export interface StationListResponse {
  success: boolean;
  count: number;
  data: StationBasic[];
}

export interface ProductsResponse {
  success: boolean;
  products: string[];
}

export interface BrandsResponse {
  success: boolean;
  brands: string[];
}

export interface HealthResponse {
  status: string;
  version: string;
}

export interface SearchParams {
  lat?: number;
  lng?: number;
  product?: string;
  nearest?: boolean;
  store?: boolean;
  cheapest?: boolean;
}

export interface ListParams {
  region?: string;
  comuna?: string;
  product?: string;
  store?: boolean;
}

@Injectable({
  providedIn: 'root'
})
export class Gastations {
  private readonly api = BASE_URL;

  constructor(private http: HttpClient) {}

  search(params: SearchParams): Observable<StationResponse> {
    let httpParams = new HttpParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null) httpParams = httpParams.set(k, String(v));
    });
    return this.http.get<StationResponse>(`${this.api}/api/stations/search`, { params: httpParams });
  }

  list(params: ListParams = {}): Observable<StationListResponse> {
    let httpParams = new HttpParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v === undefined || v === null) return;
      if (typeof v === 'boolean') {
        if (v) httpParams = httpParams.set(k, 'true');
        return;
      }
      httpParams = httpParams.set(k, String(v));
    });
    console.log('[GasStations.list] params:', httpParams.toString());
    return this.http.get<StationListResponse>(`${this.api}/api/stations`, { params: httpParams });
  }

  getById(id: string): Observable<StationBasic> {
    return this.http.get<StationBasic>(`${this.api}/api/stations/${encodeURIComponent(id)}`);
  }

  getProducts(): Observable<ProductsResponse> {
    return this.http.get<ProductsResponse>(`${this.api}/api/products`);
  }

  getBrands(): Observable<BrandsResponse> {
    return this.http.get<BrandsResponse>(`${this.api}/api/brands`);
  }

  health(): Observable<HealthResponse> {
    return this.http.get<HealthResponse>(`${this.api}/health`);
  }
}
