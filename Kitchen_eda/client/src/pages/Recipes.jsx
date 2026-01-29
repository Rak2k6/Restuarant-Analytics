import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { updateMapping } from '../api';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { Edit, Save, X, Loader2, Table, PieChart as PieChartIcon } from 'lucide-react';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8', '#82ca9d', '#ffc658', '#ff7300'];

const Recipes = () => {
    const [mapping, setMapping] = useState([]);
    const [viewMode, setViewMode] = useState("chart"); // chart | table
    const [isEditing, setIsEditing] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [loadingText, setLoadingText] = useState("");
    const [editedData, setEditedData] = useState([]);

    useEffect(() => {
        loadData();
    }, []);

    const loadData = () => {
        setIsLoading(true);
        setLoadingText("Loading recipes... This takes a few seconds.");
        const API_URL = import.meta.env.PROD ? '' : 'http://localhost:8000';
        axios.get(`${API_URL}/mapping`).then(r => {
            setMapping(r.data.mapping);
            setEditedData(r.data.mapping);
            setIsLoading(false);
        }).catch(e => {
            console.error(e);
            setIsLoading(false);
        });
    };

    const handleSave = async () => {
        setIsLoading(true);
        setLoadingText("Saving recipe changes... Please wait.");
        try {
            await updateMapping(editedData);
            setIsEditing(false);
            loadData(); // Refresh
        } catch (e) {
            alert("Failed to save: " + e.message);
            setIsLoading(false);
        }
    };

    const handleInputChange = (index, field, value) => {
        const newData = [...editedData];
        newData[index] = { ...newData[index], [field]: value };
        setEditedData(newData);
    };

    // Group data by dish for Pie Charts
    const dishes = {};
    mapping.forEach(row => {
        if (!dishes[row.item_name]) {
            dishes[row.item_name] = [];
        }
        dishes[row.item_name].push({
            name: row.ingredient,
            value: row.qty_per_plate,
            unit: row.unit
        });
    });

    return (
        <div className="space-y-6">
            <div className="bg-gray-800 rounded-xl border border-gray-700 p-6 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                <div>
                    <h3 className="text-xl font-bold mb-1">Recipe Composition</h3>
                    <p className="text-gray-400 text-sm">Manage ingredients and quantities per dish</p>
                </div>

                <div className="flex gap-2">
                    <div className="bg-gray-700 rounded-lg p-1 flex">
                        <button
                            onClick={() => setViewMode("chart")}
                            className={`p-2 rounded ${viewMode === 'chart' ? 'bg-gray-600 text-white' : 'text-gray-400 hover:text-white'}`}
                            title="Chart View"
                        >
                            <PieChartIcon size={20} />
                        </button>
                        <button
                            onClick={() => setViewMode("table")}
                            className={`p-2 rounded ${viewMode === 'table' ? 'bg-gray-600 text-white' : 'text-gray-400 hover:text-white'}`}
                            title="Table/Edit View"
                        >
                            <Table size={20} />
                        </button>
                    </div>

                    {viewMode === 'table' && (
                        isEditing ? (
                            <>
                                <button onClick={handleSave} disabled={isLoading} className="flex items-center gap-2 bg-green-600 hover:bg-green-500 text-white px-4 py-2 rounded-lg transition-colors disabled:opacity-50">
                                    {isLoading ? <Loader2 className="animate-spin" size={18} /> : <Save size={18} />}
                                    Save
                                </button>
                                <button onClick={() => setIsEditing(false)} disabled={isLoading} className="flex items-center gap-2 bg-gray-600 hover:bg-gray-500 text-white px-4 py-2 rounded-lg transition-colors">
                                    <X size={18} /> Cancel
                                </button>
                            </>
                        ) : (
                            <button onClick={() => setIsEditing(true)} className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded-lg transition-colors">
                                <Edit size={18} /> Edit Recipes
                            </button>
                        )
                    )}
                </div>
            </div>

            {isLoading && (
                <div className="p-4 bg-blue-500/10 text-blue-400 text-center text-sm font-medium animate-pulse border-b border-blue-500/20 rounded-lg">
                    <div className="flex items-center justify-center gap-2">
                        <Loader2 className="animate-spin" size={16} />
                        {loadingText}
                    </div>
                </div>
            )}

            {viewMode === 'chart' && (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {Object.keys(dishes).map((dishName) => (
                        <div key={dishName} className="bg-gray-800 border border-gray-700 rounded-xl p-4 flex flex-col items-center">
                            <h4 className="font-semibold text-lg mb-4 text-center text-blue-400">{dishName}</h4>
                            <div className="w-full h-64">
                                <ResponsiveContainer width="100%" height="100%">
                                    <PieChart>
                                        <Pie
                                            data={dishes[dishName]}
                                            cx="50%"
                                            cy="50%"
                                            innerRadius={60}
                                            outerRadius={80}
                                            fill="#8884d8"
                                            paddingAngle={5}
                                            dataKey="value"
                                        >
                                            {dishes[dishName].map((entry, index) => (
                                                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                            ))}
                                        </Pie>
                                        <Tooltip
                                            contentStyle={{ backgroundColor: '#1f2937', borderColor: '#374151', color: '#fff' }}
                                            formatter={(value, name, props) => [`${value} ${props.payload.unit}`, name]}
                                        />
                                    </PieChart>
                                </ResponsiveContainer>
                            </div>
                            <div className="mt-4 w-full">
                                <ul className="text-xs text-gray-400 space-y-1">
                                    {dishes[dishName].slice(0, 5).map((ing, i) => (
                                        <li key={i} className="flex justify-between">
                                            <span className="flex items-center gap-2">
                                                <span className="w-2 h-2 rounded-full" style={{ backgroundColor: COLORS[i % COLORS.length] }}></span>
                                                {ing.name}
                                            </span>
                                            <span>{ing.value} {ing.unit}</span>
                                        </li>
                                    ))}
                                    {dishes[dishName].length > 5 && <li className="text-center italic pt-1">+ {dishes[dishName].length - 5} more</li>}
                                </ul>
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {viewMode === 'table' && (
                <div className="bg-gray-800 rounded-xl border border-gray-700 overflow-hidden">
                    <div className="overflow-x-auto max-h-[70vh]">
                        <table className="w-full text-left text-sm text-gray-400">
                            <thead className="bg-gray-900 text-gray-200 uppercase font-medium sticky top-0 z-10">
                                <tr>
                                    <th className="px-6 py-4">Dish Name</th>
                                    <th className="px-6 py-4">Ingredient</th>
                                    <th className="px-6 py-4">Qty Per Plate</th>
                                    <th className="px-6 py-4">Unit</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-gray-700">
                                {(isEditing ? editedData : mapping).slice(0, 100).map((row, i) => (
                                    <tr key={i} className="hover:bg-gray-700/30">
                                        <td className="px-6 py-4 font-medium text-white">{row.item_name}</td>
                                        <td className="px-6 py-4">{row.ingredient}</td>
                                        <td className="px-6 py-4">
                                            {isEditing ? (
                                                <input
                                                    type="number"
                                                    value={row.qty_per_plate}
                                                    onChange={(e) => handleInputChange(i, 'qty_per_plate', e.target.value)}
                                                    className="bg-gray-700 text-white px-2 py-1 rounded w-20 border border-gray-600 focus:border-blue-500 outline-none"
                                                />
                                            ) : (
                                                <span>{row.qty_per_plate}</span>
                                            )}
                                        </td>
                                        <td className="px-6 py-4">{row.unit}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                        <p className="p-4 text-xs text-center text-gray-500">Showing first 100 items (edit to save)</p>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Recipes;
