const NotFoundPage = () => {
    const style1 = {
        color: 'white',
        margin: '100px auto 0',
        fontSize: '44px'
    }
    const style2 = {
        color: 'white',
        margin: '0 auto',
        fontSize: '44px',
    }

    return (
        <>
            <h1 style={style1}>404</h1>
            <h1 style={style2}>Page Not Found</h1>
        </>
    )
}

export default NotFoundPage