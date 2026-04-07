def get_extract_query(last_id):
    # Usamos o last_id diretamente no WHERE. 
    # Se last_id for 0, ele traz tudo desde 2024.
    return f"""
    SELECT 
        Circuit = PlantDescription, 
        EventID, 
        PlantID, 
        Plant = PlantTypeDescription,
        PlantGroup = PlantGroupDescription, 
        [Date] = ProductionDate, 
        Shift = ShiftDescription, 
        StartTime = EventStart, 
        EndTime = EventEnd,
        Duration = EventDuration / 60.0,
        [Description] = CASE 
            WHEN CodeGroup = 'WEATHER' AND ClassificationCode <> 'OS' 
            THEN 'Power Outage as result of bad weather conditions' 
            ELSE EventDescription END,
        ReasonCode = Code, 
        ReasonDescription = CodeDescription, 
        Discipline = DisciplineDescription,
        CategoryCode = CASE 
            WHEN CodeGroup = 'WEATHER' AND ClassificationCode <> 'OS' 
            THEN 'EDMO' ELSE CodeGroup END,
        CategoryDescription = CASE 
            WHEN CodeGroup = 'WEATHER' AND ClassificationCode <> 'OS' 
            THEN 'EDM Outage and desanding' ELSE CodeGroupDescription END,
        AssetTypeCode = CASE 
            WHEN EquipmentCodeMissing = 1 THEN '???' 
            WHEN LEN(EquipmentCode) = 0 THEN ' ' ELSE EquipmentTypeCode END,
        AssetTypeDescription = CASE 
            WHEN EquipmentCodeMissing = 1 THEN 'Unknown' 
            WHEN LEN(EquipmentCode) = 0 THEN ' ' ELSE EquipmentTypeDescription END,
        AssetCode = CASE 
            WHEN EquipmentCodeMissing = 1 THEN '???' 
            WHEN LEN(EquipmentCode) = 0 THEN ' ' ELSE EquipmentCode END,
        AssetDescription = CASE 
            WHEN EquipmentCodeMissing = 1 THEN 'Unknown' 
            WHEN LEN(EquipmentCode) = 0 THEN ' ' ELSE EquipmentDescription END,
        ClassificationCode = ClassificationCode, 
        Classification = ClassificationDescription
    FROM dbo.EventsMaster('2025-04-04', GETDATE(), '55,54', '', '', '')
    WHERE PlantImpact <> 0 AND EventID > {last_id}
    ORDER BY EventID ASC
    """

def transform_data(df):
    # Função mantida para evitar erro de import no main.py
    return df