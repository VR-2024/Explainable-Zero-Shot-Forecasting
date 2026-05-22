import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Save, RotateCcw, Download, Upload, Settings, Database, Bell, Palette } from 'lucide-react';
import { useDashboardStore } from '../../store/useDashboardStore';

interface SettingItem {
  id: string;
  label: string;
  type: 'toggle' | 'select' | 'number' | 'text';
  value: any;
  options?: string[];
  icon: React.ReactNode;
  description: string;
}

export const SettingsPanel: React.FC = () => {
  const { 
    keyword, 
    horizon, 
    dataset, 
    startYear, 
    endYear, 
    theme, 
    setKeyword, 
    setHorizon, 
    setDataset, 
    setDateRange, 
    toggleTheme 
  } = useDashboardStore();

  const [settings, setSettings] = useState<SettingItem[]>([
    {
      id: 'autoRefresh',
      label: 'Auto Refresh Data',
      type: 'toggle',
      value: true,
      icon: <RotateCcw className="w-4 h-4" />,
      description: 'Automatically refresh forecast data every 5 minutes'
    },
    {
      id: 'notifications',
      label: 'Enable Notifications',
      type: 'toggle',
      value: true,
      icon: <Bell className="w-4 h-4" />,
      description: 'Show alerts for model performance and data updates'
    },
    {
      id: 'defaultHorizon',
      label: 'Default Forecast Horizon',
      type: 'select',
      value: horizon.toString(),
      options: ['3', '6', '12'],
      icon: <Database className="w-4 h-4" />,
      description: 'Default time period for new forecasts'
    },
    {
      id: 'confidenceThreshold',
      label: 'Confidence Threshold',
      type: 'number',
      value: 85,
      icon: <Settings className="w-4 h-4" />,
      description: 'Minimum confidence level for alerts (0-100)'
    },
    {
      id: 'theme',
      label: 'Theme Preference',
      type: 'select',
      value: theme,
      options: ['light', 'dark', 'system'],
      icon: <Palette className="w-4 h-4" />,
      description: 'Choose your preferred color theme'
    }
  ]);

  const [hasChanges, setHasChanges] = useState(false);

  const updateSetting = (id: string, value: any) => {
    setSettings(prev => prev.map(setting => 
      setting.id === id ? { ...setting, value } : setting
    ));
    setHasChanges(true);

    // Apply certain settings immediately
    if (id === 'theme') {
      if (value === 'light' || value === 'dark') {
        if (theme !== value) toggleTheme();
      }
    }
    if (id === 'defaultHorizon') {
      setHorizon(parseInt(value) as 3 | 6 | 12);
    }
  };

  const saveSettings = () => {
    // Save to localStorage
    const settingsToSave = settings.reduce((acc, setting) => {
      acc[setting.id] = setting.value;
      return acc;
    }, {} as Record<string, any>);
    
    localStorage.setItem('dashboardSettings', JSON.stringify(settingsToSave));
    setHasChanges(false);
    
    // Show success feedback
    const button = document.getElementById('save-settings-btn');
    if (button) {
      button.textContent = 'Saved!';
      setTimeout(() => {
        button.textContent = 'Save Changes';
      }, 2000);
    }
  };

  const resetSettings = () => {
    const defaultSettings = settings.map(setting => ({
      ...setting,
      value: setting.id === 'autoRefresh' || setting.id === 'notifications' ? true :
             setting.id === 'defaultHorizon' ? '6' :
             setting.id === 'confidenceThreshold' ? 85 :
             setting.id === 'theme' ? 'system' : setting.value
    }));
    setSettings(defaultSettings);
    setHasChanges(true);
  };

  const exportSettings = () => {
    const settingsToExport = settings.reduce((acc, setting) => {
      acc[setting.id] = setting.value;
      return acc;
    }, {} as Record<string, any>);
    
    const blob = new Blob([JSON.stringify(settingsToExport, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'dashboard-settings.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  const importSettings = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const imported = JSON.parse(e.target?.result as string);
        setSettings(prev => prev.map(setting => ({
          ...setting,
          value: imported[setting.id] !== undefined ? imported[setting.id] : setting.value
        })));
        setHasChanges(true);
      } catch (error) {
        alert('Invalid settings file');
      }
    };
    reader.readAsText(file);
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="max-w-4xl mx-auto bg-background/80 backdrop-blur-sm rounded-2xl border border-border/50 p-8 shadow-lg"
    >
      <div className="flex items-center justify-between mb-8">
        <div className="flex items-center gap-3">
          <div className="p-3 bg-primary/10 rounded-lg border border-primary/20">
            <Settings className="w-6 h-6 text-primary" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-foreground">Dashboard Settings</h2>
            <p className="text-sm text-muted-foreground">Configure your dashboard preferences and behavior</p>
          </div>
        </div>
        
        <div className="flex items-center gap-2">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={exportSettings}
            className="p-2 rounded-lg hover:bg-muted/50 transition-colors"
            title="Export settings"
          >
            <Download className="w-4 h-4" />
          </motion.button>
          
          <label className="p-2 rounded-lg hover:bg-muted/50 transition-colors cursor-pointer" title="Import settings">
            <Upload className="w-4 h-4" />
            <input
              type="file"
              accept=".json"
              onChange={importSettings}
              className="hidden"
            />
          </label>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {settings.map((setting, index) => (
          <motion.div
            key={setting.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="p-4 rounded-xl border border-border/50 bg-muted/30"
          >
            <div className="flex items-start gap-3">
              <div className="p-2 bg-background/50 rounded-lg border border-border/50">
                {setting.icon}
              </div>
              <div className="flex-1">
                <h3 className="font-medium text-foreground text-sm">{setting.label}</h3>
                <p className="text-xs text-muted-foreground mt-1 mb-3">{setting.description}</p>
                
                {setting.type === 'toggle' && (
                  <motion.button
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={() => updateSetting(setting.id, !setting.value)}
                    className={`relative w-12 h-6 rounded-full transition-colors ${
                      setting.value ? 'bg-accent' : 'bg-muted'
                    }`}
                  >
                    <motion.div
                      animate={{ x: setting.value ? 24 : 0 }}
                      className="absolute top-1 w-4 h-4 bg-white rounded-full shadow-sm"
                    />
                  </motion.button>
                )}
                
                {setting.type === 'select' && (
                  <select
                    value={setting.value}
                    onChange={(e) => updateSetting(setting.id, e.target.value)}
                    className="w-full p-2 text-sm bg-background border border-border/50 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent/50"
                  >
                    {setting.options?.map(option => (
                      <option key={option} value={option}>
                        {option.charAt(0).toUpperCase() + option.slice(1)}
                      </option>
                    ))}
                  </select>
                )}
                
                {setting.type === 'number' && (
                  <input
                    type="number"
                    value={setting.value}
                    onChange={(e) => updateSetting(setting.id, parseInt(e.target.value))}
                    min="0"
                    max="100"
                    className="w-full p-2 text-sm bg-background border border-border/50 rounded-lg focus:outline-none focus:ring-2 focus:ring-accent/50"
                  />
                )}
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="flex items-center justify-between pt-6 border-t border-border/50">
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={resetSettings}
          className="px-4 py-2 text-sm font-medium text-muted-foreground hover:text-foreground transition-colors"
        >
          <RotateCcw className="w-4 h-4 inline mr-2" />
          Reset to Defaults
        </motion.button>
        
        <motion.button
          id="save-settings-btn"
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={saveSettings}
          disabled={!hasChanges}
          className={`px-6 py-2 text-sm font-medium rounded-lg transition-all ${
            hasChanges 
              ? 'bg-accent text-accent-foreground hover:bg-accent/90 shadow-lg' 
              : 'bg-muted text-muted-foreground cursor-not-allowed'
          }`}
        >
          <Save className="w-4 h-4 inline mr-2" />
          Save Changes
        </motion.button>
      </div>
    </motion.div>
  );
};
