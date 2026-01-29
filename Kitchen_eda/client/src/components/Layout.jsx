import React from 'react';
import { LayoutDashboard, ShoppingBasket, ChefHat, LineChart, Settings } from 'lucide-react';

const SidebarItem = ({ icon: Icon, label, active, onClick }) => (
    <div
        className={`flex items-center gap-3 px-4 py-3 rounded-lg cursor-pointer transition-colors ${active ? 'bg-blue-600 text-white' : 'text-gray-400 hover:bg-gray-800 hover:text-white'}`}
        onClick={onClick}
    >
        <Icon size={20} />
        <span className="font-medium">{label}</span>
    </div>
);

const Layout = ({ children, activePage, setActivePage }) => {
    return (
        <div className="flex h-screen bg-gray-900 text-white font-sans">
            {/* Sidebar */}
            <div className="w-64 flex-shrink-0 border-r border-gray-800 bg-gray-950 p-4">
                <div className="flex items-center gap-3 px-2 mb-8 mt-2">
                    <div className="w-8 h-8 bg-blue-500 rounded-lg flex items-center justify-center">
                        <ChefHat size={20} className="text-white" />
                    </div>
                    <h1 className="text-xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                        SmartKitchen
                    </h1>
                </div>

                <nav className="space-y-2">
                    <SidebarItem icon={LayoutDashboard} label="Dashboard" active={activePage === 'dashboard'} onClick={() => setActivePage('dashboard')} />
                    <SidebarItem icon={ShoppingBasket} label="Inventory & Stock" active={activePage === 'inventory'} onClick={() => setActivePage('inventory')} />
                    <SidebarItem icon={ChefHat} label="Recipe Mapping" active={activePage === 'recipes'} onClick={() => setActivePage('recipes')} />
                    <SidebarItem icon={LineChart} label="Predictions" active={activePage === 'predictions'} onClick={() => setActivePage('predictions')} />
                    <SidebarItem icon={Settings} label="Settings" active={activePage === 'settings'} onClick={() => setActivePage('settings')} />
                </nav>
            </div>

            {/* Main Content */}
            <div className="flex-1 overflow-auto">
                <header className="h-16 border-b border-gray-800 bg-gray-900/50 backdrop-blur flex items-center px-6 justify-between sticky top-0 z-10">
                    <h2 className="text-lg font-semibold text-gray-200 capitalize">{activePage.replace('-', ' ')}</h2>
                    <div className="flex items-center gap-4">
                        <span className="text-sm text-gray-500">v1.0.0 (MVP)</span>
                        <div className="w-8 h-8 rounded-full bg-gray-700 flex items-center justify-center text-xs font-bold ring-2 ring-gray-800">
                            AD
                        </div>
                    </div>
                </header>
                <main className="p-6">
                    {children}
                </main>
            </div>
        </div>
    );
};

export default Layout;
