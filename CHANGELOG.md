# Changelog

All notable changes to the Flux Site Priority Poll.

## [1.1.0] - 2026-11-12

### Fixed
- **Data corruption in 3 NEON sites** - Fixed CSV parsing error that shifted field values
  - `US-xGR` (Great Smoky Mountains) - All fields now correct
  - `US-xRM` (Rocky Mountain NP) - All fields now correct  
  - `US-xSL` (North Sterling) - All fields now correct
  - Issue: Commas in site names caused incorrect field splitting during CSV import

### Added
- **Sort by Temperature (MAT)** - New sort option to order sites by mean annual temperature (warmest first)
- **Sort by Precipitation (MAP)** - New sort option to order sites by mean annual precipitation (wettest first)
- **Climate Space Plot** - Interactive scatter plot showing MAP vs MAT relationship
  - Points colored by Köppen climate class (5 major groups)
  - Rated sites shown with larger markers and outlines
  - Click points to jump to corresponding site card
  - Auto-updates with filters and search
  - Mini legend showing Köppen classes (A-E)
  - Displays axis labels and grid for easy reading
  - Located below the geographic map in the sidebar

### Changed
- Sidebar now includes both geographic map and climate plot
- Sites can be explored through three views: list, geographic map, or climate space

## [1.0.0] - 2026-11-12

### Added
- Initial release
- Single-page poll application with vanilla JavaScript
- Identity system with passcode protection
- 65 flux sites (45 NEON + 20 ICOS)
- Interactive Leaflet map with IGBP-colored markers
- Site rating system (Low/Medium/High)
- Real-time aggregated results display
- Search and filter controls (network, IGBP)
- Sort by site ID, priority, or unrated status
- Auto-save with debouncing and retry logic
- Mobile responsive design
- Dark mode support
- Admin CSV export functionality
- Google Apps Script backend
- Comprehensive documentation
