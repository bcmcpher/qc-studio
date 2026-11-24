## ADDED Requirements

### Requirement: Mosaic view

The system SHALL render a mosaic view of evenly spaced slices along one axis, from the same
scene and window as the core views, at a set pixel size.

#### Scenario: Deterministic mosaic

- **WHEN** the same input is rendered twice in the same environment
- **THEN** the mosaic PNG files are byte-identical

#### Scenario: Slice spacing

- **WHEN** a mosaic of 16 axial slices is rendered
- **THEN** the slices are evenly spaced within the brain-mask bounding box, or the MNI z range
  when a template-space image exists

### Requirement: Reference views

The system SHALL choose a reference scan for a bundle without reading ratings: a scan with the
same protocol signature, from another subject, picked by the quality score with a recorded
method. It SHALL render the reference's views with the same settings and record the reference's
`bids_name`, score and method.

#### Scenario: Best-scored reference

- **WHEN** the method is `best`
- **THEN** the reference is the candidate with the lowest quality score, and never a scan of the
  same subject

#### Scenario: No candidate

- **WHEN** no other subject has a scan with the same protocol signature and a quality score
- **THEN** the bundle has no reference views, and its note gives the reason
