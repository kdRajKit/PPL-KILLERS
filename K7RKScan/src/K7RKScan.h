#ifndef K7RkScanH
#define K7RkScanH

#include <windows.h>

void Rc4Crypt( BYTE* Data, DWORD DataSize, const BYTE* Key, DWORD KeySize );
void DriverUnload( const WCHAR* TempPath );
BOOL DriverLoad( const WCHAR* SourcePath, const WCHAR* TempPath,
                 const BYTE* Key, DWORD KeySize );
HANDLE DriverOpen( void );
void DriverSendPid( HANDLE Device, DWORD Pid );

#endif
