import { TestBed } from '@angular/core/testing';

import { Gastations } from './gastations';

describe('Gastations', () => {
  let service: Gastations;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(Gastations);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
