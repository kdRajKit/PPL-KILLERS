#include "K7RKScan.h"

void Rc4Crypt( BYTE* Data, DWORD DataSize, const BYTE* Key, DWORD KeySize )
{
    BYTE  State[256];
    BYTE  Swap;
    DWORD First  = 0;
    DWORD Second = 0;
    DWORD Index;
    DWORD Stream;

    for ( Index = 0; Index < ARRAYSIZE( State ); Index++ )
    {
        State[Index] = ( BYTE ) Index;
    }

    for ( Index = 0; Index < ARRAYSIZE( State ); Index++ )
    {
        Second        = ( Second + State[Index] + Key[Index % KeySize] ) & 0xFF;
        Swap          = State[Index];
        State[Index]  = State[Second];
        State[Second] = Swap;
    }

    Second = 0;
    for ( Index = 0; Index < DataSize; Index++ )
    {
        First         = ( First + 1 ) & 0xFF;
        Second        = ( Second + State[First] ) & 0xFF;
        Swap          = State[First];
        State[First]  = State[Second];
        State[Second] = Swap;
        Stream        = ( State[First] + State[Second] ) & 0xFF;
        Data[Index]  ^= State[Stream];
    }

    SecureZeroMemory( State, sizeof( State ) );
}
