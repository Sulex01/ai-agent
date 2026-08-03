import React, { useState, useEffect } from 'react';
import type { NavView } from './types';
import { TopNav } from './components/TopNav';
import { Sidebar } from './components/Sidebar';
import { BottomNav } from './components/BottomNav';

import { ExecutiveView } from './components/ExecutiveView';
import { MacroView } from './components/MacroView';
import { ExpectationsView } from './components/ExpectationsView';
import { RegimeView } from './components/RegimeView';
import { CrossAssetView } from './components/CrossAssetView';
import { DecisionView } from './components/DecisionView';
import { CalendarView } from './components/CalendarView';
import { PortfolioView } from './components/PortfolioView';
import { ValidationView } from './components/ValidationView';
import { ResearchView } from './components/ResearchView';

import {
  initialExecutiveData,
  initialMacroData,
  initialExpectationsData,
  initialRegimeData,
  initialCrossAssetData,
  initialDecisionData,
  initialCalendarData,
  initialValidationData,
  initialPortfolioData,
  initialResearchData,
} from './mockData';

export const App: React.FC = () => {
  const [currentView, setCurrentView] = useState<NavView>('executive');
  const [isConnected, setIsConnected] = useState(false);

  const [execData, setExecData] = useState(initialExecutiveData);
  const [macroData, setMacroData] = useState(initialMacroData);
  const [expData, setExpData] = useState(initialExpectationsData);
  const [regimeData, setRegimeData] = useState(initialRegimeData);
  const [crossAssetData, setCrossAssetData] = useState(initialCrossAssetData);
  const [decisionData, setDecisionData] = useState(initialDecisionData);
  const [calendarData, setCalendarData] = useState(initialCalendarData);
  const [validationData, setValidationData] = useState(initialValidationData);
  const [portfolioData, setPortfolioData] = useState(initialPortfolioData);
  const [researchData, setResearchData] = useState(initialResearchData);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [execRes, macroRes, expRes, regimeRes, crossRes, decisionRes, calRes, valRes, portRes, researchRes] =
          await Promise.all([
            fetch('/api/executive'),
            fetch('/api/macro'),
            fetch('/api/expectations'),
            fetch('/api/regime'),
            fetch('/api/cross-asset'),
            fetch('/api/decision'),
            fetch('/api/calendar'),
            fetch('/api/validation'),
            fetch('/api/portfolio'),
            fetch('/api/research'),
          ]);

        if (execRes.ok) setExecData(await execRes.json());
        if (macroRes.ok) setMacroData(await macroRes.json());
        if (expRes.ok) setExpData(await expRes.json());
        if (regimeRes.ok) setRegimeData(await regimeRes.json());
        if (crossRes.ok) setCrossAssetData(await crossRes.json());
        if (decisionRes.ok) setDecisionData(await decisionRes.json());
        if (calRes.ok) setCalendarData(await calRes.json());
        if (valRes.ok) setValidationData(await valRes.json());
        if (portRes.ok) setPortfolioData(await portRes.json());
        if (researchRes.ok) setResearchData(await researchRes.json());

        setIsConnected(true);
      } catch {
        setIsConnected(false);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="mc-root">
      <TopNav currentRegime={regimeData.economic_regime} isConnected={isConnected} />

      <div className="mc-body">
        <Sidebar currentView={currentView} onSelectView={setCurrentView} />

        <main className="main-workspace">
          {currentView === 'executive' && <ExecutiveView data={execData} />}
          {currentView === 'macro' && <MacroView data={macroData} />}
          {currentView === 'expectations' && <ExpectationsView data={expData} />}
          {currentView === 'regime' && <RegimeView data={regimeData} />}
          {currentView === 'cross_asset' && <CrossAssetView data={crossAssetData} />}
          {currentView === 'decision' && <DecisionView data={decisionData} />}
          {currentView === 'calendar' && <CalendarView data={calendarData} />}
          {currentView === 'portfolio' && <PortfolioView data={portfolioData} />}
          {currentView === 'validation' && <ValidationView data={validationData} />}
          {currentView === 'research' && <ResearchView data={researchData} />}
        </main>
      </div>

      {/* Bottom Bar: Timeline, Alerts, Portfolio, Research */}
      <BottomNav currentView={currentView} onSelectView={setCurrentView} />
    </div>
  );
};

export default App;
