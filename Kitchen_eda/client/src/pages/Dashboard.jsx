import React, { useEffect, useState } from 'react';
import KPICard from '../components/KPICard';
import { getEdaStats, getDishForecast, getIngredientRestock } from '../api';
import { DollarSign, Utensils, AlertTriangle, TrendingUp } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

const Dashboard = () => {
    const [stats, setStats] = useState(null);
    const [forecast, setForecast] = useState([]);
    const [restockCount, setRestockCount] = useState(0);

    useEffect(() => {
        async function loadData() {
            try {
                const statsRes = await getEdaStats();
                setStats(statsRes.data);

                const forecastRes = await getDishForecast();
                // Aggregate forecast by date
                const fData = forecastRes.data.forecast;
                // Group by item for Total Forecast chart
                const itemTotals = {};
                fData.forEach(f => {
                    itemTotals[f.item_name] = (itemTotals[f.item_name] || 0) + f.predicted_qty;
                });
                const chartData = Object.keys(itemTotals).map(k => ({ name: k, value: itemTotals[k] })).sort((a, b) => b.value - a.value).slice(0, 7);
                setForecast(chartData);

                const restockRes = await getIngredientRestock();
                const count = restockRes.data.plan.filter(i => i.reorder_needed).length;
                setRestockCount(count);

            } catch (e) {
                console.error("Failed to load dashboard data", e);
            }
        }
        loadData();
    }, []);

    if (!stats) return <div className="text-center p-10 text-gray-500">Loading Dashboard... (Make sure backend is running)</div>;

    return (
        <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <KPICard title="Total Revenue" value={`₹${(stats.total_revenue / 1000000).toFixed(2)}M`} icon={DollarSign} color="green" />
                <KPICard title="Total Transactions" value={stats.total_transactions.toLocaleString()} icon={Utensils} color="blue" />
                <KPICard title="Restock Alerts" value={restockCount} icon={AlertTriangle} color="red" subtext="Ingredients Low" />
                <KPICard title="Forecasted Demand" value={forecast.reduce((a, b) => a + b.value, 0)} icon={TrendingUp} color="purple" subtext="Next 7 Days" />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="bg-gray-800 border border-gray-700 rounded-xl p-6">
                    <h3 className="text-lg font-semibold mb-4">Top Categories (Revenue)</h3>
                    <div className="h-64">
                        {/* Using simple bars for now or simple list */}
                        <div className="space-y-3">
                            {Object.entries(stats.top_categories_revenue).map(([cat, val], idx) => (
                                <div key={cat} className="flex flex-col gap-1">
                                    <div className="flex justify-between text-sm">
                                        <span>{cat}</span>
                                        <span className="text-gray-400">₹{(val / 1000).toFixed(1)}k</span>
                                    </div>
                                    <div className="w-full bg-gray-700 h-2 rounded-full overflow-hidden">
                                        <div className="bg-blue-500 h-full" style={{ width: `${(val / Object.values(stats.top_categories_revenue)[0]) * 100}%` }}></div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>

                <div className="bg-gray-800 border-gray-700 border rounded-xl p-6">
                    <h3 className="text-lg font-semibold mb-4">Demand Forecast (Top Dishes)</h3>
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={forecast}>
                                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                                <XAxis dataKey="name" tick={{ fontSize: 12, fill: '#9CA3AF' }} interval={0} angle={-30} textAnchor="end" height={60} />
                                <YAxis stroke="#9CA3AF" />
                                <Tooltip contentStyle={{ backgroundColor: '#1f2937', borderColor: '#374151', color: '#fff' }} />
                                <Bar dataKey="value" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
