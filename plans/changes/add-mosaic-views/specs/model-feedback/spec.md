## ADDED Requirements

### Requirement: Images-only variant

An adapter SHALL offer an images-only variant that sends the views and the acquisition section
and leaves out the metric, outlier and quality score sections.

#### Scenario: Images only

- **WHEN** a bundle is sent in the images-only variant
- **THEN** the rendered prompt has the views and the acquisition, and no IQM name or value
