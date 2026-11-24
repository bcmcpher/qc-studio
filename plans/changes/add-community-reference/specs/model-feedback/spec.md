## ADDED Requirements

### Requirement: Study and community evidence

The prompt SHALL tell the model that a metric outside the community range in its direction of
concern, or a high quality score, is a concern, and that a percentile within the study is
context only. When the bundle has no community reference, the prompt SHALL say so.

#### Scenario: Typical for the study, outside the community range

- **WHEN** a metric is at the 50th percentile of the study and flagged against the community
- **THEN** the rendered prompt lists it under the community flags, and the prompt rule names
  community flags as concerns

#### Scenario: No community data

- **WHEN** the bundle has no reference rows
- **THEN** the rendered prompt states that no community comparison is available
