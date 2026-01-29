import React, { useEffect, useState } from 'react';
import { getIngredientRestock, updateInventory } from '../api';
import { AlertTriangle, CheckCircle, Edit, Save, X, Loader2 } from 'lucide-react';

const Inventory = () => {
    const [data, setData] = useState([]);
    const [isEditing, setIsEditing] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [loadingText, setLoadingText] = useState("");
    const [editedData, setEditedData] = useState([]);

    useEffect(() => {
        loadData();
    }, []);

    const loadData = () => {
        setIsLoading(true);
        setLoadingText("Loading inventory data... This may take a few seconds.");
        getIngredientRestock().then(r => {
            setData(r.data.plan);
            setEditedData(r.data.plan); // Initialize edit buffer
            setIsLoading(false);
        }).catch(e => {
            console.error(e);
            setIsLoading(false);
        });
    };

    const handleEditToggle = () => {
        if (isEditing) {
            // Cancel logic
            setEditedData(data); // Revert
        }
        setIsEditing(!isEditing);
    };

    const handleInputChange = (index, field, value) => {
        const newData = [...editedData];
        newData[index] = { ...newData[index], [field]: value };
        setEditedData(newData);
    };

    const handleSave = async () => {
        setIsLoading(true);
        setLoadingText("Saving changes... This may take a few seconds. Do not close.");

        const payload = editedData.map(item => ({
            ingredient: item.ingredient,
            unit: item.unit,
            shelf_life_days: parseInt(item.shelf_life_days),
            current_stock_qty: parseFloat(item.current_stock),
            reorder_point_days: 7,
            max_stock_days: 7
        }));

        try {
            await updateInventory(payload);
            setIsEditing(false);
            loadData(); // Reload to refresh
        } catch (e) {
            alert("Failed to save changes: " + e.message);
            setIsLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            <div className="bg-gray-800 rounded-xl border border-gray-700 overflow-hidden">
                <div className="p-6 border-b border-gray-700 flex justify-between items-center">
                    <div>
                        <h3 className="text-xl font-bold">Restock Recommendations</h3>
                        <span className="text-sm text-gray-400">Based on Shelf Life & Forecast</span>
                    </div>
                    <div className="flex gap-2">
                        {isEditing ? (
                            <>
                                <button onClick={handleSave} disabled={isLoading} className="flex items-center gap-2 bg-green-600 hover:bg-green-500 text-white px-4 py-2 rounded-lg transition-colors disabled:opacity-50">
                                    {isLoading ? <Loader2 className="animate-spin" size={18} /> : <Save size={18} />}
                                    Save
                                </button>
                                <button onClick={handleEditToggle} disabled={isLoading} className="flex items-center gap-2 bg-gray-600 hover:bg-gray-500 text-white px-4 py-2 rounded-lg transition-colors">
                                    <X size={18} /> Cancel
                                </button>
                            </>
                        ) : (
                            <button onClick={handleEditToggle} className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded-lg transition-colors">
                                <Edit size={18} /> Edit Stock
                            </button>
                        )}
                    </div>
                </div>

                {isLoading && (
                    <div className="p-4 bg-blue-500/10 text-blue-400 text-center text-sm font-medium animate-pulse border-b border-blue-500/20">
                        <div className="flex items-center justify-center gap-2">
                            <Loader2 className="animate-spin" size={16} />
                            {loadingText}
                        </div>
                    </div>
                )}

                <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm text-gray-400">
                        <thead className="bg-gray-900 text-gray-200 uppercase font-medium">
                            <tr>
                                <th className="px-6 py-4">Ingredient</th>
                                <th className="px-6 py-4">Shelf Life (Days)</th>
                                <th className="px-6 py-4">Current Stock</th>
                                <th className="px-6 py-4">7-Day Usage</th>
                                <th className="px-6 py-4">Status</th>
                                {!isEditing && <th className="px-6 py-4">Action</th>}
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-700">
                            {(isEditing ? editedData : data).slice(0, 100).map((row, i) => (
                                <tr key={i} className="hover:bg-gray-700/30">
                                    <td className="px-6 py-4 font-medium text-white">{row.ingredient}</td>

                                    {/* Shelf Life */}
                                    <td className="px-6 py-4">
                                        {isEditing ? (
                                            <input
                                                type="number"
                                                value={row.shelf_life_days}
                                                onChange={(e) => handleInputChange(i, 'shelf_life_days', e.target.value)}
                                                className="bg-gray-700 text-white px-2 py-1 rounded w-20 border border-gray-600 focus:border-blue-500 outline-none"
                                            />
                                        ) : (
                                            <span className="text-gray-400">{row.shelf_life_days} days</span>
                                        )}
                                    </td>

                                    {/* Current Stock */}
                                    <td className="px-6 py-4">
                                        {isEditing ? (
                                            <div className="flex items-center gap-2">
                                                <input
                                                    type="number"
                                                    value={row.current_stock}
                                                    onChange={(e) => handleInputChange(i, 'current_stock', e.target.value)}
                                                    className="bg-gray-700 text-white px-2 py-1 rounded w-24 border border-gray-600 focus:border-blue-500 outline-none"
                                                />
                                                <span className="text-xs">{row.unit}</span>
                                            </div>
                                        ) : (
                                            <span>{row.current_stock} {row.unit}</span>
                                        )}
                                    </td>

                                    <td className="px-6 py-4">{isEditing ? '-' : `${row.predicted_usage_in_period.toFixed(1)} ${row.unit}`}</td>

                                    <td className="px-6 py-4">
                                        {!isEditing && (
                                            row.reorder_needed ? (
                                                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-500/20 text-red-400 border border-red-500/30">
                                                    <AlertTriangle size={12} /> Low Stock
                                                </span>
                                            ) : (
                                                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-500/20 text-green-400 border border-green-500/30">
                                                    <CheckCircle size={12} /> Healthy
                                                </span>
                                            )
                                        )}
                                        {isEditing && <span className="text-gray-600 italic">Editing...</span>}
                                    </td>

                                    {!isEditing && (
                                        <td className="px-6 py-4">
                                            {row.reorder_needed && (
                                                <button className="bg-blue-600 hover:bg-blue-500 text-white px-3 py-1 rounded text-xs transition-colors">
                                                    Order {row.suggested_reorder_qty.toFixed(0)} {row.unit}
                                                </button>
                                            )}
                                        </td>
                                    )}
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};

export default Inventory;
