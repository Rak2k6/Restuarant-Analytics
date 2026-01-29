import React from 'react';

const KPICard = ({ title, value, subtext, trend, icon: Icon, color = "blue" }) => {
    const colorClasses = {
        blue: "bg-blue-500/10 text-blue-500",
        green: "bg-green-500/10 text-green-500",
        purple: "bg-purple-500/10 text-purple-500",
        orange: "bg-orange-500/10 text-orange-500",
    };

    return (
        <div className="bg-gray-800 border border-gray-700 rounded-xl p-5 shadow-sm">
            <div className="flex justify-between items-start mb-4">
                <div>
                    <p className="text-gray-400 text-sm font-medium mb-1">{title}</p>
                    <h3 className="text-2xl font-bold text-white">{value}</h3>
                </div>
                <div className={`p-2 rounded-lg ${colorClasses[color]}`}>
                    {Icon && <Icon size={20} />}
                </div>
            </div>
            {(subtext || trend) && (
                <div className="flex items-center gap-2 text-sm">
                    {trend && (
                        <span className={trend > 0 ? "text-green-400" : "text-red-400"}>
                            {trend > 0 ? "+" : ""}{trend}%
                        </span>
                    )}
                    <span className="text-gray-500">{subtext}</span>
                </div>
            )}
        </div>
    );
};

export default KPICard;
