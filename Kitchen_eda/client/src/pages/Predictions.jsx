import React, { useEffect, useState } from 'react';
import { getDishForecast, getIngredientRestock } from '../api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, CartesianGrid } from 'recharts';

const Predictions = () => {
    const [dishForecast, setDishForecast] = useState([]);
    const [ingRestock, setIngRestock] = useState([]);

    useEffect(() => {
        // Dish Forecast for Graph
        getDishForecast().then(r => {
            const raw = r.data.forecast;
            // Aggergate by date for graph
            const pivoted = {};
            raw.forEach(item => {
                if (!pivoted[item.forecast_date]) {
                    pivoted[item.forecast_date] = { date: item.forecast_date };
                }
                pivoted[item.forecast_date][item.item_name] = item.predicted_qty;
            });
            setDishForecast(Object.values(pivoted).sort((a, b) => new Date(a.date) - new Date(b.date)));
        });

        // Ingredient Restock Plan (includes predicted usage AND suggested buy)
        getIngredientRestock().then(r => setIngRestock(r.data.plan));
    }, []);

    // Extract all dish names for chart colors
    const dishNames = dishForecast.length > 0 ? Object.keys(dishForecast[0]).filter(k => k !== 'date') : [];
    const colors = ["#8884d8", "#82ca9d", "#ffc658", "#ff7300", "#0088fe", "#00C49F", "#FFBB28", "#FF8042"];

    return (
        <div className="space-y-8">
            {/* Dish Forecast Graph */}
            <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                <h3 className="text-xl font-bold mb-6 flex items-center gap-2">
                    Dish Demand Forecast
                    <span className="text-xs bg-purple-500/20 text-purple-400 px-2 py-1 rounded">Next 7 Days</span>
                </h3>
                <div className="h-[400px] w-full">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={dishForecast}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                            <XAxis dataKey="date" stroke="#9CA3AF" />
                            <YAxis stroke="#9CA3AF" />
                            <Tooltip
                                contentStyle={{ backgroundColor: '#1f2937', borderColor: '#374151', color: '#fff' }}
                                itemStyle={{ color: '#e5e7eb' }}
                            />
                            <Legend wrapperStyle={{ paddingTop: '20px' }} />
                            {dishNames.map((dish, i) => (
                                <Bar key={dish} dataKey={dish} stackId="a" fill={colors[i % colors.length]} />
                            ))}
                        </BarChart>
                    </ResponsiveContainer>
                </div>
            </div>

            {/* Ingredient Plan Table */}
            <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                    Ingredient Action Plan
                    <span className="text-xs bg-green-500/20 text-green-400 px-2 py-1 rounded">Buying Guide</span>
                </h3>
                <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm text-gray-400">
                        <thead className="bg-gray-750 text-gray-200 uppercase font-medium">
                            <tr>
                                <th className="px-4 py-3">Ingredient</th>
                                <th className="px-4 py-3">Current Stock</th>
                                <th className="px-4 py-3">Predicted Usage</th>
                                <th className="px-4 py-3 text-right">To Buy (Qty)</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-700">
                            {ingRestock.slice(0, 100).map((row, i) => (
                                <tr key={i} className={`hover:bg-gray-700/50 ${row.reorder_needed ? 'bg-red-500/5' : ''}`}>
                                    <td className="px-4 py-3 font-medium text-white">{row.ingredient}</td>
                                    <td className="px-4 py-3">{row.current_stock} {row.unit}</td>
                                    <td className="px-4 py-3">{row.predicted_usage_in_period.toFixed(1)} {row.unit}</td>
                                    <td className="px-4 py-3 text-right">
                                        {row.reorder_needed ? (
                                            <span className="text-red-400 font-bold bg-red-500/20 px-2 py-1 rounded">
                                                {row.suggested_reorder_qty.toFixed(1)} {row.unit}
                                            </span>
                                        ) : (
                                            <span className="text-gray-600">-</span>
                                        )}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                    <p className="p-4 text-xs text-center text-gray-500">Showing top 100 ingredients</p>
                </div>
            </div>
        </div>
    );
};

export default Predictions;
