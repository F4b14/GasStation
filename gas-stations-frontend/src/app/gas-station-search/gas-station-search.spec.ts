import { ComponentFixture, TestBed } from '@angular/core/testing';

import { GasStationSearch } from './gas-station-search';

describe('GasStationSearch', () => {
  let component: GasStationSearch;
  let fixture: ComponentFixture<GasStationSearch>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [GasStationSearch]
    })
    .compileComponents();

    fixture = TestBed.createComponent(GasStationSearch);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
