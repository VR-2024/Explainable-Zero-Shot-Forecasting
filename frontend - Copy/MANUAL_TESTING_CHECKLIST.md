# Manual Testing Checklist - All Buttons & Interactions

**Testing Date:** March 25, 2026  
**Tester:** AI Assistant  
**Status:** In Progress

---

## 🎯 Testing Methodology

Each component will be tested by:
1. Starting the dev server
2. Clicking every button
3. Testing every interaction
4. Verifying expected behavior
5. Documenting results

---

## 📋 Component Testing Checklist

### 1. Navbar Component
**Location:** Top of page, always visible

- [ ] **Search Input Field**
  - Type keyword and press Enter
  - Expected: Triggers new forecast
  - Status: 

- [ ] **Horizon Selector - 3m Button**
  - Click to select 3-month horizon
  - Expected: Updates forecast to 3 months
  - Status: 

- [ ] **Horizon Selector - 6m Button**
  - Click to select 6-month horizon
  - Expected: Updates forecast to 6 months
  - Status: 

- [ ] **Horizon Selector - 12m Button**
  - Click to select 12-month horizon
  - Expected: Updates forecast to 12 months
  - Status: 

- [ ] **Dataset Toggle - Trends Button**
  - Click to select Google Trends data
  - Expected: Switches to Trends dataset
  - Status: 

- [ ] **Dataset Toggle - arXiv Button**
  - Click to select arXiv data
  - Expected: Switches to arXiv dataset
  - Status: 

- [ ] **Export CSV Button** (Download icon)
  - Click to export data
  - Expected: Downloads CSV file
  - Status: 

- [ ] **Theme Toggle Button** (Sun/Moon icon)
  - Click to toggle theme
  - Expected: Switches between light/dark mode
  - Status: 

---

### 2. Command Palette
**Trigger:** Press Ctrl+K or Cmd+K

- [ ] **Open Command Palette**
  - Press Ctrl+K
  - Expected: Palette opens
  - Status: 

- [ ] **Search Input**
  - Type search query
  - Expected: Filters commands
  - Status: 

- [ ] **Close Button (X)**
  - Click X button
  - Expected: Closes palette
  - Status: 

- [ ] **Escape Key**
  - Press Escape
  - Expected: Closes palette
  - Status: 

- [ ] **Arrow Key Navigation**
  - Press Up/Down arrows
  - Expected: Navigates through commands
  - Status: 

- [ ] **Enter Key Execution**
  - Press Enter on selected command
  - Expected: Executes command
  - Status: 

- [ ] **Theme Toggle Command**
  - Select "Switch to Light/Dark Mode"
  - Expected: Toggles theme
  - Status: 

---

### 3. Main Tabs Navigation
**Location:** Below hero section

- [ ] **Forecast Overview Tab**
  - Click tab
  - Expected: Shows forecast dashboard
  - Status: 

- [ ] **Run Forecast Tab**
  - Click tab
  - Expected: Shows forecast runner
  - Status: 

- [ ] **History Tab**
  - Click tab
  - Expected: Shows historical data viewer
  - Status: 

- [ ] **Comparison Tab**
  - Click tab
  - Expected: Shows model comparison
  - Status: 

- [ ] **XAI Explainer Tab**
  - Click tab
  - Expected: Shows XAI components
  - Status: 

- [ ] **System Tab**
  - Click tab
  - Expected: Shows system monitoring
  - Status: 

- [ ] **Reports Tab**
  - Click tab
  - Expected: Shows report generation
  - Status: 

- [ ] **Settings Tab**
  - Click tab
  - Expected: Shows settings panel
  - Status: 

---

### 4. Quick Actions Panel
**Location:** Forecast Overview tab

- [ ] **Run New Forecast Button**
  - Click button
  - Expected: Triggers new forecast
  - Status: 

- [ ] **View Historical Data Button**
  - Click button
  - Expected: Switches to History tab
  - Status: 

- [ ] **Compare Models Button**
  - Click button
  - Expected: Switches to Comparison tab
  - Status: 

- [ ] **Export Results Button**
  - Click button
  - Expected: Downloads CSV file
  - Status: 

---

### 5. Forecast Chart Component
**Location:** Forecast Overview tab, main chart

- [ ] **View Data / Hide Data Button**
  - Click to toggle data table
  - Expected: Shows/hides forecast data table
  - Status: 

- [ ] **Maximize Button**
  - Click maximize icon
  - Expected: Expands chart (if implemented)
  - Status: 

- [ ] **Chart Hover Interactions**
  - Hover over data points
  - Expected: Shows tooltips
  - Status: 

---

### 6. Benchmark Table Component
**Location:** Forecast Overview tab, right side

- [ ] **Expand View Button** (Maximize icon)
  - Click maximize icon
  - Expected: Opens modal with full table
  - Status: 

- [ ] **View Full Model Protocol Stack Button**
  - Click button at bottom of table
  - Expected: Opens modal with all models
  - Status: 

- [ ] **Modal Close Button (X)**
  - Click X in modal
  - Expected: Closes modal
  - Status: 

- [ ] **Modal Backdrop Click**
  - Click outside modal
  - Expected: Closes modal
  - Status: 

- [ ] **Modal Close Stack Button**
  - Click "Close Stack" button in modal
  - Expected: Closes modal
  - Status: 

---

### 7. Forecast Runner Component
**Location:** Run Forecast tab

- [ ] **Initialize Forecast Protocol Button**
  - Click button
  - Expected: Starts forecast pipeline
  - Status: 

- [ ] **Progress Indicator**
  - Watch during execution
  - Expected: Shows progress through stages
  - Status: 

- [ ] **Stage Completion Indicators**
  - Watch checkmarks
  - Expected: Shows completed stages
  - Status: 

---

### 8. Historical Data Viewer
**Location:** History tab

- [ ] **Keyword Selector Dropdown**
  - Click dropdown
  - Expected: Shows keyword options
  - Status: 

- [ ] **Google Trends Filter Button**
  - Click button
  - Expected: Filters to Trends data
  - Status: 

- [ ] **arXiv Repos Filter Button**
  - Click button
  - Expected: Filters to arXiv data
  - Status: 

- [ ] **Export Dataset (CSV) Button**
  - Click button
  - Expected: Downloads CSV file
  - Status: 

- [ ] **Pagination Previous Button** (Left arrow)
  - Click left arrow
  - Expected: Goes to previous page
  - Status: 

- [ ] **Pagination Next Button** (Right arrow)
  - Click right arrow
  - Expected: Goes to next page
  - Status: 

- [ ] **Table Row Hover**
  - Hover over rows
  - Expected: Highlights row
  - Status: 

---

### 9. Model Comparison Component
**Location:** Comparison tab

- [ ] **Performance Bar Chart**
  - View bars
  - Expected: Shows model performance
  - Status: 

- [ ] **Benchmark Table Integration**
  - Check table display
  - Expected: Shows benchmark metrics
  - Status: 

---

### 10. XAI Heatmap Component
**Location:** XAI Explainer tab, left side

- [ ] **Heatmap Hover Interactions**
  - Hover over cells
  - Expected: Shows attention weights
  - Status: 

- [ ] **Heatmap Zoom/Pan**
  - Try to zoom/pan
  - Expected: Interactive chart (if enabled)
  - Status: 

---

### 11. XAI SHAP Component
**Location:** XAI Explainer tab, right side

- [ ] **Filter Features Button**
  - Click button
  - Expected: Opens feature filter (if implemented)
  - Status: 

- [ ] **Bar Chart Hover**
  - Hover over bars
  - Expected: Shows SHAP values
  - Status: 

- [ ] **Bubble Chart Hover**
  - Hover over bubbles
  - Expected: Shows importance values
  - Status: 

---

### 12. XAI Narrative Component
**Location:** XAI Explainer tab, bottom

- [ ] **Scroll Left Button** (Left chevron)
  - Click left arrow
  - Expected: Scrolls timeline left
  - Status: 

- [ ] **Scroll Right Button** (Right chevron)
  - Click right arrow
  - Expected: Scrolls timeline right
  - Status: 

- [ ] **Event Card Hover**
  - Hover over event cards
  - Expected: Highlights card
  - Status: 

- [ ] **Event Card Click**
  - Click event card
  - Expected: Shows details (if implemented)
  - Status: 

---

### 13. System Monitoring Component
**Location:** System tab

- [ ] **CPU Gauge**
  - Watch gauge
  - Expected: Updates in real-time
  - Status: 

- [ ] **Memory Gauge**
  - Watch gauge
  - Expected: Updates in real-time
  - Status: 

- [ ] **Disk Gauge**
  - Watch gauge
  - Expected: Updates in real-time
  - Status: 

- [ ] **Cache Gauge**
  - Watch gauge
  - Expected: Updates in real-time
  - Status: 

- [ ] **Model Status Table**
  - View table
  - Expected: Shows active models
  - Status: 

---

### 14. Reports Tab
**Location:** Reports tab

- [ ] **Generate Document Button**
  - Click button
  - Expected: Downloads text report
  - Status: 

---

### 15. Settings Tab
**Location:** Settings tab

- [ ] **Reset Defaults Button**
  - Click button
  - Expected: Resets settings (if implemented)
  - Status: 

- [ ] **Save Changes Button**
  - Click button
  - Expected: Saves settings (if implemented)
  - Status: 

---

### 16. Stats Cards
**Location:** Below hero section

- [ ] **Card Hover Animation**
  - Hover over cards
  - Expected: Cards lift up
  - Status: 

---

### 17. Recent Activity Feed
**Location:** Forecast Overview tab

- [ ] **Activity Item Hover**
  - Hover over items
  - Expected: Highlights item
  - Status: 

---

### 18. Headline Prediction
**Location:** Hero section (when forecast data available)

- [ ] **Prediction Display**
  - View prediction
  - Expected: Shows dynamic insight
  - Status: 

---

## 🔍 Additional Interaction Tests

### Keyboard Shortcuts
- [ ] **/ (Slash) - Focus Search**
  - Press / key
  - Expected: Focuses navbar search
  - Status: 

- [ ] **Ctrl+K - Command Palette**
  - Press Ctrl+K
  - Expected: Opens command palette
  - Status: 

- [ ] **Escape - Close Modals**
  - Press Escape
  - Expected: Closes any open modal
  - Status: 

### Responsive Design
- [ ] **Mobile View**
  - Resize to mobile width
  - Expected: Layout adapts
  - Status: 

- [ ] **Tablet View**
  - Resize to tablet width
  - Expected: Layout adapts
  - Status: 

- [ ] **Desktop View**
  - Full desktop width
  - Expected: Optimal layout
  - Status: 

### Theme Switching
- [ ] **Light to Dark**
  - Toggle theme
  - Expected: Smooth transition
  - Status: 

- [ ] **Dark to Light**
  - Toggle theme
  - Expected: Smooth transition
  - Status: 

---

## 📊 Test Summary

**Total Buttons/Interactions:** 80+  
**Tested:** 0  
**Passed:** 0  
**Failed:** 0  
**Not Implemented:** 0  

---

## 🐛 Issues Found

None yet - testing in progress

---

## ✅ Next Steps

1. Start dev server
2. Test each button systematically
3. Document results
4. Fix any issues found
5. Re-test failed items
