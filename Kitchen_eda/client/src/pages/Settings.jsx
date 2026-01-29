import React, { useState } from 'react';
import axios from 'axios';
import { Upload, FileUp, CheckCircle, AlertCircle } from 'lucide-react';

const FileUploadCard = ({ title, type, description, acceptedFormats }) => {
    const [status, setStatus] = useState("idle"); // idle, uploading, success, error
    const [message, setMessage] = useState("");

    const handleFileChange = async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        setStatus("uploading");
        const formData = new FormData();
        formData.append("file", file);

        // Pass 'type' as query param
        const API_URL = import.meta.env.PROD ? '' : 'http://localhost:8000';

        try {
            await axios.post(`${API_URL}/upload?type=${type}`, formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            });
            setStatus("success");
            setMessage("Uploaded successfully!");
            // Reset after 3 seconds
            setTimeout(() => { setStatus("idle"); setMessage(""); }, 3000);
        } catch (error) {
            console.error(error);
            setStatus("error");
            setMessage("Upload failed. Try again.");
        }
    };

    return (
        <div className="bg-gray-800 border border-gray-700 rounded-xl p-6">
            <div className="flex items-start justify-between mb-4">
                <div>
                    <h3 className="text-lg font-bold text-white">{title}</h3>
                    <p className="text-sm text-gray-400 mt-1">{description}</p>
                </div>
                <div className={`p-2 rounded-lg ${status === 'success' ? 'bg-green-500/10 text-green-500' : 'bg-blue-500/10 text-blue-500'}`}>
                    {status === 'success' ? <CheckCircle size={20} /> : <FileUp size={20} />}
                </div>
            </div>

            <div className="mt-4">
                <label className="flex flex-col items-center justify-center w-full h-32 border-2 border-gray-600 border-dashed rounded-lg cursor-pointer hover:bg-gray-700/50 transition-colors">
                    <div className="flex flex-col items-center justify-center pt-5 pb-6">
                        <Upload className="w-8 h-8 mb-3 text-gray-400" />
                        <p className="mb-2 text-sm text-gray-400"><span className="font-semibold">Click to upload</span></p>
                        <p className="text-xs text-gray-500">{acceptedFormats}</p>
                    </div>
                    <input type="file" className="hidden" onChange={handleFileChange} />
                </label>
            </div>

            {message && (
                <div className={`mt-3 text-sm flex items-center gap-2 ${status === 'error' ? 'text-red-400' : 'text-green-400'}`}>
                    {status === 'error' ? <AlertCircle size={14} /> : <CheckCircle size={14} />}
                    {message}
                </div>
            )}
        </div>
    );
};

const Settings = () => {
    return (
        <div className="max-w-4xl mx-auto space-y-8">
            <div>
                <h2 className="text-2xl font-bold mb-2">Data Management</h2>
                <p className="text-gray-400">Update your datasets to retrain models and refresh inventory.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <FileUploadCard
                    title="Sales Transaction Data"
                    type="sales"
                    description="Upload main sales CSV. Should contain columns: item_name, quantity, transaction_date."
                    acceptedFormats=".csv"
                />
                <FileUploadCard
                    title="Recipe Mapping (BOM)"
                    type="mapping"
                    description="Maps dishes to ingredients. Columns: item_name, ingredient, qty_per_plate."
                    acceptedFormats=".csv"
                />
                <FileUploadCard
                    title="Ingredient Stock Master"
                    type="stock"
                    description="Current stock levels and shelf life. Columns: ingredient, current_stock_qty, shelf_life_days."
                    acceptedFormats=".csv"
                />
            </div>
        </div>
    );
};

export default Settings;
