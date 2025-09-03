import { Component, OnInit, OnDestroy, AfterViewInit, Inject } from '@angular/core';
import { CommonModule, isPlatformBrowser } from '@angular/common';
import { ReactiveFormsModule, FormBuilder } from '@angular/forms';
import { Subscription } from 'rxjs';
import { Gastations, StationBasic } from '../Service/gastations';
import type * as Leaflet from 'leaflet';
import { PLATFORM_ID } from '@angular/core';

interface UiStation {
  id: string;
  compania: string;
  direccion: string;
  comuna: string;
  region: string;
  productos: { [k: string]: number };
  tiene_tienda: boolean;
  updatedAt: string;
  lat: number;
  lng: number;
}

@Component({
  selector: 'app-gas-station-search',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './gas-station-search.html',
  styleUrls: ['./gas-station-search.scss'] // <-- corregido (antes styleUrl)
})
export class GasStationSearch implements OnInit, OnDestroy, AfterViewInit {
  private fb = new FormBuilder();
  constructor(private api: Gastations, @Inject(PLATFORM_ID) private platformId: Object) {
    this.isBrowser = isPlatformBrowser(platformId);
  }

  form = this.fb.group({
    address: [''],
    brand: [''],
    product: [''],
    store: [false]
  });

  private sub?: Subscription;
  private all: UiStation[] = [];
  private filtered: UiStation[] = [];
  private _loading = false;
  private _selected: UiStation | null = null;
  errorMsg: string | null = null;
  brands: string[] = [];
  products: string[] = [];

  private L?: typeof Leaflet;
  private leafletMap?: Leaflet.Map;
  private markersLayer?: Leaflet.LayerGroup;
  private isBrowser = false;
  private userMarker?: Leaflet.Marker;
  private userCircle?: Leaflet.Circle;
  locating = false;
  private markerIndex = new Map<string, Leaflet.Marker>(); // <- NUEVO
  recommendedId: string | null = null;
  private userPos: { lat: number; lng: number } | null = null;
  private userPosReady = false; // NUEVO
  private justLocated = false; // NUEVO

  ngOnInit(): void {

  }


  private mapStation(st: StationBasic): UiStation {
    return {
      id: st.id,
      compania: st.compania,
      direccion: st.direccion,
      comuna: st.comuna,
      region: st.region,
      productos: st.productos,
      tiene_tienda: st.tiene_tienda,
      updatedAt: new Date().toISOString(),
      lat: st.latitud,
      lng: st.longitud
    };
  }

  ngAfterViewInit(): void {
      this.load();
    this.loadBrands();
    this.loadProducts();
    this.form.valueChanges.subscribe(() => {
      this.applyLocalFilters();
    });
    if (this.isBrowser) {
      import('leaflet').then(mod => {
        this.L = mod;
        this.fixDefaultIcon();
        (this.L as any).Icon.Default.imagePath = '';
        this.initMap();
        this.locateUser(); // Esto ahora solo obtiene la ubicación
      });
    }
  }

  private fixDefaultIcon(): void {
    if (!this.L) return;
    (this.L as any).Icon.Default.mergeOptions({
      iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
      iconUrl:       'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
      shadowUrl:     'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png'
    });
  }

  private initMap(): void {
    if (!this.L || !this.isBrowser) return;

    // Si ya tenemos la posición del usuario, centra el mapa ahí
    const center: [number, number] = this.userPos
    ? [this.userPos.lat, this.userPos.lng]
    : [-33.45, -70.66];

    this.leafletMap = this.L.map('map', {
      center: center,
      zoom: this.userPos ? 14 : 5,
      closePopupOnClick: false
    });

    console.log('Mapa inicializado', this.leafletMap);
    const osm = this.L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap',
      maxZoom: 19
    }).addTo(this.leafletMap);

    osm.on('load', () => {
      console.info('Tiles cargados');
      this.leafletMap?.invalidateSize();
    });
    osm.on('tileerror', (e: any) => console.warn('Tile error', e.tile?.src));

    this.markersLayer = this.L.layerGroup().addTo(this.leafletMap);
    this.updateMarkers();
    setTimeout(() => this.leafletMap?.invalidateSize(), 0);
    window.addEventListener('resize', this.onResize);
  }

  private onResize = () => {
    if (this.leafletMap) this.leafletMap.invalidateSize();
  };

  ngOnDestroy(): void {
    this.sub?.unsubscribe();
    if (this.isBrowser) {
      window.removeEventListener('resize', this.onResize);
    }
  }

  private updateMarkers(): void {
    if (!this.L || !this.leafletMap || !this.markersLayer) return;
    this.markersLayer.clearLayers();
    this.markerIndex.clear();
    if (!this.filtered.length) {
      this.leafletMap.invalidateSize();
      return;
    }
    const bounds: Leaflet.LatLngExpression[] = [];

    this.filtered.forEach(s => {
      if (isFinite(s.lat) && isFinite(s.lng)) {
        const marker = this.L!.marker([s.lat, s.lng], {
          title: s.direccion,
          icon: this.stationIcon(s)
        })
        .bindPopup(this.buildPopup(s), {
          closeButton: false,
          autoClose: false,
          closeOnClick: false,
          className: 'gs-popup'
        });

        marker.on('click', () => { this._selected = s; });
        marker.addTo(this.markersLayer!);
        this.markerIndex.set(s.id, marker);
        bounds.push([s.lat, s.lng]);
      }
    });
    if (bounds.length && !this.justLocated) {
      this.leafletMap.fitBounds(bounds as any, { padding: [30, 30] });
    }
    this.justLocated = false;
    this.leafletMap.invalidateSize();
  }
  private stationIcon(s: UiStation): Leaflet.DivIcon {
    const brand = this.shortBrand(s.compania);
    return this.L!.divIcon({
      className: 'gs-marker' + (s.id === this.recommendedId ? ' rec' : ''),
      html: `<div class="pin">
               <span class="fuel">⛽</span>
               <span class="brand">${brand}</span>
             </div>`,
      iconSize: [46, 30],
      iconAnchor: [23, 30],
      popupAnchor: [0, -28]
    });
  }

  // NUEVO: acorta la marca si es muy larga
  private shortBrand(b: string): string {
    b = b.trim();
    if (b.length <= 7) return b.toUpperCase();
    return b.slice(0,7).toUpperCase();
  }

  private openSelectedPopup(): void {
    // Ya están todos abiertos; solo centra si quieres
    if (this._selected && this.leafletMap) {
      this.leafletMap.setView([this._selected.lat, this._selected.lng], Math.max(this.leafletMap.getZoom(), 13));
    }
  }

  private buildPopup(s: UiStation): string {
    const productosHtml = Object.entries(s.productos)
      .map(([k, v]) =>
        `<div class="p"><span class="icon">⛽</span><span class="k">${k}:</span> <span class="v">${v.toLocaleString('es-CL')} $/L</span></div>`
      ).join('');
    const badge = s.id === this.recommendedId
      ? `<div class="badge-rec">Recomendada ⭐</div>` : '';
    return `
      <div class="st-popup">
        ${badge}
        <div class="brand">${s.compania}</div>
        <div class="addr">${s.direccion}<br>${s.comuna}, ${s.region}</div>
        <div class="prices">${productosHtml}</div>
        <div class="updated">Actualizado: ${new Date(s.updatedAt).toLocaleString('es-CL')}</div>
      </div>
    `;
  }

  private load(): void {
    const started = performance.now();
    console.log('[GasStationSearch.load] form value:', this.form.value);
    this._loading = true;
    this.errorMsg = null;
    const { product, store } = this.form.value;
    this.sub = this.api.list({
      product: product || undefined,
      store: store || false
    }).subscribe({
      next: res => {
        console.log('[GasStationSearch.load] respuesta completa:', res);
        this.all = res.data.map(d => this.mapStation(d));
        this.applyLocalFilters();
        this.fetchRecommendation(); // <-- Llama siempre aquí
        this._loading = false;
      },
      error: err => {
        console.log('[GasStationSearch.load] error:', err, 'duración ms:', (performance.now()-started).toFixed(1));
        this.errorMsg = 'Error al cargar estaciones';
        this.all = [];
        this.filtered = [];
        this._loading = false;
        this.updateMarkers();
      }
    });
  }

  submit(): void {
    this.load();
  }

  private applyLocalFilters(): void {
    const { address, brand } = this.form.value;
    const addressWords = address ? address.toLowerCase().split(/\s+/).filter(Boolean) : [];
    this.filtered = this.all.filter(s =>
      (!brand || s.compania === brand) &&
      (
        !addressWords.length ||
        addressWords.every(word =>
          (s.direccion + ' ' + s.comuna + ' ' + s.region).toLowerCase().includes(word)
        )
      )
    );
    if (this._selected && !this.filtered.find(s => s.id === this._selected!.id)) {
      this._selected = null;
    }
    this.updateMarkers();

    // Si no hay resultados, limpia la recomendación
    if (!this.filtered.length) {
      this.recommendedId = null;
    }
  }

  select(s: UiStation): void {
    this._selected = s;
    if (this.leafletMap && isFinite(s.lat) && isFinite(s.lng)) {
      this.leafletMap.setView([s.lat, s.lng], Math.max(this.leafletMap.getZoom(), 13));
      this.openSelectedPopup();
    }
  }

  loading(): boolean { return this._loading; }
  stations(): UiStation[] { return this.filtered; }
  selected(): UiStation | null { return this._selected; }

  // Estadísticas de precios por tipo
  private valuesFor(tipo: string): number[] {
    return this.filtered.flatMap(s =>
      Object.entries(s.productos)
        .filter(([k]) => k.includes(tipo)) // ejemplo simple
        .map(([, v]) => v)
    );
  }
  minPrice(tipo: string): number | undefined {
    const vals = this.valuesFor(tipo);
    return vals.length ? Math.min(...vals) : undefined;
  }
  maxPrice(tipo: string): number | undefined {
    const vals = this.valuesFor(tipo);
    return vals.length ? Math.max(...vals) : undefined;
  }

  private loadBrands(): void {
    this.api.getBrands().subscribe({
      next: res => this.brands = res.brands,
      error: _ => this.brands = []
    });
  }

  private loadProducts(): void {
    this.api.getProducts().subscribe({
      next: res => this.products = res.products,
      error: _ => this.products = []
    });
  }

  locateUser(): void {
  if (!this.L || !this.leafletMap) return;
  this.locating = true;
  navigator.geolocation.getCurrentPosition(
    pos => {
      this.userPos = { lat: pos.coords.latitude, lng: pos.coords.longitude };
      this.userPosReady = true;
      if (!this.userPos || !this.leafletMap || !this.L) {
        this.locating = false;
        return;
      }
      if (this.userMarker) {
        this.userMarker.setLatLng([this.userPos.lat, this.userPos.lng]);
      } else {
        const icon = this.L.Icon && this.L.Icon.Default ? new this.L.Icon.Default() : undefined;
        this.userMarker = this.L.marker([this.userPos.lat, this.userPos.lng], {
          title: 'Tu ubicación',
          icon: icon
        }).addTo(this.leafletMap);
      }
      this.justLocated = true; // <-- Marca que fue por ubicación
      this.leafletMap.setView([this.userPos.lat, this.userPos.lng], 15);
      this.locating = false;

      this.fetchRecommendation(); // <-- Llama siempre aquí
    },
    err => {
      this.locating = false;
      alert('No se pudo obtener tu ubicación');
    }
  );
}

  private fetchRecommendation(): void {
  if (!this.userPos) {
    this.recommendedId = null;
    this.applyLocalFilters();
    return;
  }
  const { product, store } = this.form.value;
  const params: any = {
    lat: this.userPos.lat,
    lng: this.userPos.lng
  };
  if (product) params.product = product;
  if (store) params.store = store;
  console.log('Buscando recomendación con params', params);
  this.api.search(params).subscribe({
    next: res => {
      this.recommendedId = res.data?.id || null;
      this.applyLocalFilters();
    },
    error: _ => {
      this.recommendedId = null;
      this.applyLocalFilters();
    }
  });
}
}
