FoamFile { version 2.0; format ascii; class dictionary; object controlDict.T; }
application scalarTransportFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 5500; deltaT 1;
writeControl timeStep; writeInterval 500; purgeWrite 2;
writeFormat ascii; writePrecision 8; timeFormat general; runTimeModifiable true;
